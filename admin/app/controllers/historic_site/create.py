from flask import render_template, flash, redirect, url_for, request, session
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
from app.services.minio import helpers


# -------- helpers de choices --------
def _get_province_choices():
    provinces = Province.get_all()
    return [(0, "Seleccione una provincia")] + [(p.id, p.name) for p in provinces]


def _get_city_choices(province_id: int | None):
    if not province_id or int(province_id) <= 0:
        return []
    cities = City.get_by_province(int(province_id))
    return [(c.id, c.name) for c in cities]


def _get_category_choices():
    return [(c.id, c.name) for c in SiteCategory.get_all()]


def _get_conservation_status_choices():
    return [(s.id, s.name) for s in ConservationStatus.get_all()]


def _get_tag_choices():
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

            # Crear el sitio histórico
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

            # Procesar imágenes con metadatos
            uploaded_files = request.files.getlist('images')

            # Obtener el número total de imágenes
            total_images = request.form.get('total_images', '0')
            total_images = int(total_images) if total_images.isdigit() else 0

            if uploaded_files and any(f.filename for f in uploaded_files):
                # Filtrar archivos vacíos
                valid_files = [f for f in uploaded_files if f.filename]

                # Validar que no exceda el máximo de 10 imágenes
                if len(valid_files) > 10:
                    flash("Solo se pueden subir hasta 10 imágenes por sitio.", "warning")
                    valid_files = valid_files[:10]

                try:
                    # Crear lista de metadatos de imágenes
                    images_metadata = []
                    for index in range(len(valid_files)):
                        description = request.form.get(f'image_description_{index}', '').strip()
                        order = request.form.get(f'image_order_{index}', str(index))

                        images_metadata.append({
                            'description': description if description else None,
                            'order': int(order) if order.isdigit() else index
                        })

                    # Subir archivos a MinIO con metadatos
                    helpers.create_multiple_images_with_metadata(
                        user=user,
                        historic_site_id=site.id,
                        files=valid_files,
                        metadata=images_metadata,
                        set_first_as_cover=True
                    )

                    flash(f"Sitio histórico creado exitosamente.", "success")

                except Exception as e:
                    flash(f"El sitio fue creado pero hubo un error al subir las imágenes: {str(e)}", "warning")
            else:
                flash("Sitio histórico creado correctamente (sin imágenes).", "success")

            return redirect(url_for("historic_site.create"))

        except ValueError as e:
            flash(f"Error al crear el sitio: {str(e)}", "danger")
            return render_template(
                "historic_site/create.html",
                form=form,
                cities_by_province=cities_by_province
            ), 400
        except Exception as e:
            flash("No fue posible crear el sitio histórico. Error interno.", "danger")
            print(f"Error en create: {e}")  # Para debugging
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