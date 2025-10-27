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
import json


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


def _process_images_from_request(user_id: int, site_id: int):
    """
    Procesa las imágenes subidas desde el formulario

    Args:
        user_id: ID del usuario
        site_id: ID del sitio histórico

    Returns:
        Tupla (éxito: bool, mensaje: str, cantidad: int)
    """
    try:
        # Obtener archivos de imágenes
        uploaded_files = request.files.getlist('images')

        # Filtrar archivos válidos
        valid_files = [f for f in uploaded_files if f and f.filename]

        if not valid_files:
            return True, "Sitio creado sin imágenes", 0

        # Validar límite de 10 imágenes
        if len(valid_files) > 10:
            valid_files = valid_files[:10]

        # Obtener metadatos desde el campo oculto
        images_metadata_json = request.form.get('images_metadata', '[]')

        try:
            images_metadata_list = json.loads(images_metadata_json)
        except json.JSONDecodeError:
            images_metadata_list = []

        # Crear lista de metadatos compatible con el helper
        metadata = []
        for index in range(len(valid_files)):
            # Buscar metadatos correspondientes
            img_meta = next(
                (item for item in images_metadata_list if item.get('order') == index),
                {}
            )

            metadata.append({
                'description': img_meta.get('description', '').strip() or None,
                'order': index
            })

        # Subir imágenes con metadatos
        created_images = helpers.create_multiple_images_with_metadata(
            user=user_id,
            historic_site_id=site_id,
            files=valid_files,
            metadata=metadata,
        )

        return True, f"Sitio creado con {len(created_images)} imagen(es)", len(created_images)

    except ValueError as e:
        return False, f"Error al procesar imágenes: {str(e)}", 0
    except Exception as e:
        return False, f"Error inesperado al subir imágenes: {str(e)}", 0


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

            # Procesar imágenes
            success, message, img_count = _process_images_from_request(user_id, site.id)

            if success:
                flash(f"Sitio histórico '{site.name}' creado exitosamente. {message}", "success")
            else:
                flash(f"Sitio histórico '{site.name}' creado, pero: {message}", "warning")

            # Redirigir al listado o a crear otro
            return redirect(url_for("historic_site.create"))

        except ValueError as e:
            db.session.rollback()
            flash(f"Error al crear el sitio: {str(e)}", "danger")

        except Exception as e:
            db.session.rollback()
            flash("No fue posible crear el sitio histórico. Error interno.", "danger")
            print(f"Error en create: {e}")  # Para debugging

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