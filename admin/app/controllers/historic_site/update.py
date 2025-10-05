from flask import render_template, redirect, url_for, request, flash, session
from sqlalchemy import select
from app.controllers.historic_site import historic_site_bp
from app.database.database import db
from app.database.models import HistoricSite
from app.database.models.city import City
from app.database.models.province import Province
from app.database.models.site_category import SiteCategory
from app.database.models.conservation_status import ConservationStatus
from app.database.models.tag import Tag
from app.forms.historic_site.create import HistoricSiteForm

# -------- helpers de choices --------
def _get_province_choices():
    provinces = Province.get_all()
    # placeholder primero (id=0)
    return [(0, "Seleccione una provincia")] + [(p.id, p.name) for p in provinces]

def _get_city_choices(province_id: int | None):
    if not province_id or int(province_id) <= 0:
        return []  # el JS muestra "Seleccione una ciudad"
    cities = City.get_by_province(int(province_id))
    return [(c.id, c.name) for c in cities]

def _get_category_choices():
    return [(c.id, c.name) for c in SiteCategory.get_all()]

def _get_conservation_status_choices():
    return [(s.id, s.name) for s in ConservationStatus.get_all()]

def _get_tag_choices():
    # checkboxes
    return [(t.id, t.name) for t in Tag.get_all_tags()]



@historic_site_bp.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    site = HistoricSite.find(id)
    if not site:
        flash("Sitio histórico no encontrado.", "danger")
        return redirect(url_for("historic_site.index"))
    form = HistoricSiteForm()
    form.province.choices = _get_province_choices()
    form.category_id.choices = _get_category_choices()
    form.conservation_status_id.choices = _get_conservation_status_choices()
    form.tag_ids.choices = _get_tag_choices()

    if request.method == "POST":
        form.city.choices = _get_city_choices(form.province.data)
    else:
        current_province_id = site.city_rel.province_id if site.city_rel else 0
        form.province.data = current_province_id  # preseleccionar provincia actual
        form.city.choices = _get_city_choices(current_province_id)  # cargar opciones de esa provincia
        form.city.data = site.city_id  # preseleccionar ciudad actual



    rows = db.session.execute(select(City)).scalars().all()
    cities_by_province = {}
    for c in rows:
        cities_by_province.setdefault(c.province_id, []).append({"id": c.id, "name": c.name})

    # Si es GET, pre-llenar el formulario con los datos actuales
    if request.method == "GET":
        form.name.data = site.name
        form.brief_description.data = site.brief_description
        form.full_description.data = site.full_description
        form.latitude.data = site.latitude
        form.longitude.data = site.longitude
        form.inauguration_year.data = site.inauguration_year
        form.category_id.data = site.category_id
        form.conservation_status_id.data = site.conservation_status_id
        form.tag_ids.data = [tag.id for tag in site.tags]

    if form.validate_on_submit():
        try:
            user = session.get('user_id')
            selected_tags = request.form.getlist("tag_ids")
            tag_ids = [int(t) for t in selected_tags if t.isdigit()]

            site.update(
                user=user,
                name=form.name.data,
                brief_description=form.brief_description.data,
                full_description=form.full_description.data,
                city=int(form.city.data),
                province=int(form.province.data),
                latitude=form.latitude.data,
                longitude=form.longitude.data,
                conservation_status=int(form.conservation_status_id.data),
                category=int(form.category_id.data),
                inauguration_year=form.inauguration_year.data,
                tag_ids=tag_ids
            )
            db.session.commit()

            flash("Sitio histórico actualizado correctamente.", "success")


        except ValueError as e:
            flash(f"Error al actualizar el sitio: {str(e)}", "danger")
            return render_template("historic_site/update.html", form=form, site=site,cities_by_province=cities_by_province), 400
        return redirect(url_for('historic_site.index'))
    return render_template("historic_site/update.html", form=form, site=site,cities_by_province=cities_by_province)










