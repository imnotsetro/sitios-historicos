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


def _get_province_choices():
    """Obtiene las opciones de provincias"""
    provinces = Province.get_all()
    return [(0, "Seleccione una provincia")] + [(p.id, p.name) for p in provinces]


def _get_city_choices(province_id: int | None):
    """Obtiene las opciones de ciudades por provincia"""
    if not province_id or int(province_id) <= 0:
        return []
    cities = City.get_by_province(int(province_id))
    return [(c.id, c.name) for c in cities]


def _get_category_choices():
    """Obtiene las opciones de categorías"""
    return [(c.id, c.name) for c in SiteCategory.get_all()]


def _get_conservation_status_choices():
    """Obtiene las opciones de estados de conservación"""
    return [(s.id, s.name) for s in ConservationStatus.get_all()]


def _get_tag_choices():
    """Obtiene las opciones de tags"""
    return [(t.id, t.name) for t in Tag.get_all_tags()]


def _get_cities_by_province_dict():
    """Obtiene un diccionario de ciudades agrupadas por provincia para JS"""
    rows = db.session.execute(select(City)).scalars().all()
    cities_by_province = {}
    for city in rows:
        cities_by_province.setdefault(city.province_id, []).append({
            "id": city.id,
            "name": city.name
        })
    return cities_by_province


@historic_site_bp.route("/create", methods=["GET", "POST"])
def create():
    """
    Controlador para crear un nuevo sitio histórico

    GET: Muestra el formulario de creación
    POST: Procesa y crea el sitio histórico con sus imágenes
    """
    form = HistoricSiteForm()

    # Cargar choices para los SelectFields
    form.province.choices = _get_province_choices()
    form.category_id.choices = _get_category_choices()
    form.conservation_status_id.choices = _get_conservation_status_choices()
    form.tag_ids.choices = _get_tag_choices()

    # Cargar ciudades según el contexto
    if request.method == "POST":
        # En POST, cargar ciudades de la provincia seleccionada para validación
        form.city.choices = _get_city_choices(form.province.data)
    else:
        # En GET, dejar vacío (se llenará con JavaScript)
        form.city.choices = []

    # Obtener diccionario de ciudades por provincia para JavaScript
    cities_by_province = _get_cities_by_province_dict()

    # Procesar formulario si es válido
    if form.validate_on_submit():
        try:
            user_id = session.get('user_id')

            if not user_id:
                flash("Debe iniciar sesión para crear un sitio", "danger")
                return redirect(url_for('auth.login'))

            # Obtener tags seleccionados
            selected_tags = form.tag_ids.data or []
            tag_ids = [int(t) for t in selected_tags if str(t).isdigit()]

            # Revisar que se haya enviado al menos una imagen
            if 'images' not in request.files or len(request.files.getlist('images')) == 0:
                flash("Debe subir al menos una imagen del sitio histórico.", "danger")
                return render_template(
                    "historic_site/create.html",
                    form=form,
                    cities_by_province=cities_by_province
                )

            # Crear el sitio histórico
            site = HistoricSite.create(
                user=user_id,
                name=form.name.data.strip(),
                brief_description=form.brief_description.data.strip(),
                full_description=form.full_description.data.strip(),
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

            # Procesar imágenes usando el helper
            try:
                success, message, img_count = helpers.process_images_from_request(user_id, site.id)

                # Si llegamos aquí, las imágenes se procesaron correctamente
                flash(f"Sitio histórico '{site.name}' creado exitosamente. {message}", "success")

            except ValueError as img_error:
                # Error de validación de imágenes
                flash(f"Error: {str(img_error)}", "danger")
                return render_template(
                    "historic_site/create.html",
                    form=form,
                    cities_by_province=cities_by_province
                )

            # Redirigir al listado o a crear otro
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
            return render_template(
                "historic_site/create.html",
                form=form,
                cities_by_province=cities_by_province
            ), 400

    # Mostrar errores de validación
    if form.errors:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", "danger")

    return render_template(
        "historic_site/create.html",
        form=form,
        cities_by_province=cities_by_province
    )