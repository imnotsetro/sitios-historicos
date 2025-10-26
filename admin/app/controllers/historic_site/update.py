from flask import render_template, redirect, url_for, request, flash, session, abort
from sqlalchemy import select
from app.controllers.historic_site import historic_site_bp
from app.database.database import db
from app.database.models import HistoricSite, SiteHistory, User, SiteImage
from app.database.models.city import City
from app.database.models.province import Province
from app.database.models.site_category import SiteCategory
from app.database.models.conservation_status import ConservationStatus
from app.database.models.tag import Tag
from app.forms.historic_site.create import HistoricSiteForm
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

    # Verificar permisos para historial
    user = User.find_by_id(session.get('user_id'))
    can_view_history = user and user.has_permission('historic_site_history_index')

    history_pagination = None
    action_types = []
    users = []

    if can_view_history:
        page = request.args.get('page', 1, type=int)
        filters = {
            'user_id': request.args.get('user_id', type=int),
            'action_type_id': request.args.get('action_type_id', type=int),
            'date_from': request.args.get('date_from'),
            'date_to': request.args.get('date_to')
        }

        history_pagination = SiteHistory.get_site_history_paginated(
            site_id=id,
            page=page,
            per_page=25,
            **filters
        )

        action_types = SiteHistory.get_action_types_for_site(id)
        users = SiteHistory.get_users_for_site(id)

    # Configurar choices de ciudad
    if request.method == "POST":
        form.city.choices = _get_city_choices(form.province.data)
    else:
        current_province_id = site.city_rel.province_id if site.city_rel else 0
        form.province.data = current_province_id
        form.city.choices = _get_city_choices(current_province_id)
        form.city.data = site.city_id

    # Diccionario de ciudades por provincia para JavaScript
    rows = db.session.execute(select(City)).scalars().all()
    cities_by_province = {}
    for c in rows:
        cities_by_province.setdefault(c.province_id, []).append({"id": c.id, "name": c.name})

    # Pre-llenar formulario en GET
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
            user_id = session.get('user_id')
            selected_tags = request.form.getlist("tag_ids")
            tag_ids = [int(t) for t in selected_tags if t.isdigit()]

            # 1. Actualizar datos básicos del sitio
            site.update(
                user=user_id,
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

            # 2. Procesar eliminación de imágenes existentes
            images_to_delete = request.form.get('images_to_delete', '')
            deleted_count = 0

            if images_to_delete:
                for img_id in images_to_delete.split(','):
                    if img_id.strip().isdigit():
                        try:
                            helpers.delete_site_image(
                                user=user_id,
                                image_id=int(img_id),
                                delete_from_storage=True
                            )
                            deleted_count += 1
                        except Exception as e:
                            flash(f"Error al eliminar imagen {img_id}: {str(e)}", "warning")

            if deleted_count > 0:
                flash(f"{deleted_count} imagen(es) eliminada(s) correctamente.", "info")

            # 3. Procesar reordenamiento de imágenes existentes
            # El orden viene del campo hidden 'images_order' que contiene IDs separados por coma
            images_order = request.form.get('images_order', '')

            if images_order:
                ordered_ids = [int(img_id) for img_id in images_order.split(',') if img_id.strip().isdigit()]

                try:
                    # Reordenar todas las imágenes según el nuevo orden
                    helpers.reorder_site_images(
                        user=user_id,
                        historic_site_id=site.id,
                        image_ids_in_order=ordered_ids
                    )

                    # La primera imagen en el orden es automáticamente la portada
                    if ordered_ids:
                        # Desmarcar todas las portadas actuales
                        for img in site.images:
                            if img.is_cover and img.id != ordered_ids[0]:
                                helpers.update_image_metadata(
                                    user=user_id,
                                    image_id=img.id,
                                    is_cover=False
                                )

                        # Marcar la primera como portada
                        helpers.update_image_metadata(
                            user=user_id,
                            image_id=ordered_ids[0],
                            is_cover=True
                        )

                    flash("Orden de imágenes actualizado correctamente.", "info")

                except Exception as e:
                    flash(f"Error al reordenar imágenes: {str(e)}", "warning")

            # 4. Actualizar descripciones de imágenes existentes
            updated_descriptions = 0

            for key in request.form:
                if key.startswith('existing_image_description_'):
                    img_id = key.replace('existing_image_description_', '')
                    if img_id.isdigit():
                        description = request.form.get(key, '').strip()
                        try:
                            image = SiteImage.find(int(img_id))
                            if image and image.historic_site_id == site.id:
                                # Solo actualizar si cambió
                                old_description = image.description or ''
                                if old_description != description:
                                    helpers.update_image_metadata(
                                        user=user_id,
                                        image_id=int(img_id),
                                        description=description if description else None
                                    )
                                    updated_descriptions += 1
                        except Exception as e:
                            flash(f"Error al actualizar descripción: {str(e)}", "warning")

            if updated_descriptions > 0:
                flash(f"{updated_descriptions} descripción(es) actualizada(s).", "info")

            # 5. Agregar nuevas imágenes
            new_uploaded_files = request.files.getlist('new_images')
            total_new_images = request.form.get('total_new_images', '0')
            total_new_images = int(total_new_images) if total_new_images.isdigit() else 0

            if new_uploaded_files and any(f.filename for f in new_uploaded_files):
                # Filtrar archivos vacíos
                valid_files = [f for f in new_uploaded_files if f.filename]

                # Verificar límite de 10 imágenes totales
                current_images_count = SiteImage.count_by_site(site.id)
                remaining_slots = 10 - current_images_count

                if len(valid_files) > remaining_slots:
                    flash(
                        f"Solo puedes agregar {remaining_slots} imagen(es) más. Se agregarán las primeras {remaining_slots}.",
                        "warning"
                    )
                    valid_files = valid_files[:remaining_slots]

                if valid_files:
                    try:
                        # Crear lista de metadatos
                        images_metadata = []
                        for index in range(len(valid_files)):
                            description = request.form.get(f'new_image_description_{index}', '').strip()
                            order = request.form.get(f'new_image_order_{index}', str(index))

                            images_metadata.append({
                                'description': description if description else None,
                                'order': int(order) if order.isdigit() else index
                            })

                        # Determinar si la primera nueva imagen debe ser portada
                        # Solo si no hay imágenes existentes
                        set_first_as_cover = (current_images_count == 0)

                        # Subir archivos
                        helpers.create_multiple_images_with_metadata(
                            user=user_id,
                            historic_site_id=site.id,
                            files=valid_files,
                            metadata=images_metadata,
                            set_first_as_cover=set_first_as_cover
                        )

                        flash(f"{len(valid_files)} imagen(es) agregada(s) correctamente.", "success")

                    except Exception as e:
                        flash(f"Error al agregar imágenes: {str(e)}", "warning")

            db.session.commit()
            flash("Sitio histórico actualizado correctamente.", "success")
            return redirect(url_for('historic_site.update', id=site.id))

        except ValueError as e:
            flash(f"Error al actualizar el sitio: {str(e)}", "danger")
            db.session.rollback()
        except Exception as e:
            flash(f"Error inesperado: {str(e)}", "danger")
            db.session.rollback()
            print(f"Error en update: {e}")  # Para debugging

    return render_template(
        "historic_site/update.html",
        form=form,
        site=site,
        cities_by_province=cities_by_province,
        history_pagination=history_pagination,
        can_view_history=can_view_history,
        action_types=action_types,
        users=users,
        current_filters={
            'user_id': request.args.get('user_id', type=int),
            'action_type_id': request.args.get('action_type_id', type=int),
            'date_from': request.args.get('date_from', ''),
            'date_to': request.args.get('date_to', '')
        }
    )