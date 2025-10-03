from flask import Blueprint, render_template, flash, redirect, url_for, request, session
from sqlalchemy import select
from app.database.database import db
from app.database.models.city import City
from app.database.models.province import Province
from app.database.models.site_category import SiteCategory
from app.database.models.conservation_status import ConservationStatus
from app.database.models.historic_site import HistoricSite
from app.database.models.tag import Tag
from app.forms.historic_site.create import HistoricSiteForm
from app.controllers.historic_site import historic_site_bp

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

@historic_site_bp.route("/create", methods=["GET", "POST"])
def create():
    form = HistoricSiteForm()

    # cargar choices base
    form.province.choices = _get_province_choices()
    form.category_id.choices = _get_category_choices()
    form.conservation_status_id.choices = _get_conservation_status_choices()
    form.tag_ids.choices = _get_tag_choices()

    # ciudad: en POST, repoblar según provincia para que valide; en GET, vacío (rellena JS)
    if request.method == "POST":
        form.city.choices = _get_city_choices(form.province.data)
    else:
        form.city.choices = []

    # construir diccionario para JS {province_id: [{id,name}...]}
    rows = db.session.execute(select(City)).scalars().all()
    cities_by_province = {}
    for c in rows:
        cities_by_province.setdefault(c.province_id, []).append({"id": c.id, "name": c.name})

    if form.validate_on_submit():
        try:
            user = session.get('user_id')

            selected_tags = request.form.getlist("tag_ids")
            tag_ids = [int(t) for t in selected_tags if t.isdigit()]

            site = HistoricSite.create(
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
                tag_ids=tag_ids,
                is_visible=False
            )

            flash("Sitio histórico creado correctamente.", "success")
            return redirect(url_for("historic_site_create.create_post", new=1))

        except ValueError as e:
            flash(f"Error al crear el sitio: {str(e)}", "danger")
            return render_template(
                "historic_site/create.html",
                form=form,
                cities_by_province=cities_by_province
            ), 400
        except Exception as e:
            flash("No fue posible crear el sitio histórico. Error interno.", "danger")
            return render_template(
                "historic_site/create.html",
                form=form,
                cities_by_province=cities_by_province
            ), 400

    return render_template(
        "historic_site/create.html",
        form=form,
        cities_by_province=cities_by_province
    )

