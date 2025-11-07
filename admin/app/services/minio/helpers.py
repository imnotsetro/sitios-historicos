from typing import List, Dict
from flask import current_app, request
from werkzeug.datastructures import FileStorage
from app.database.models import SiteImage
from app.database.database import db
import json


def create_multiple_images_with_metadata(
        user: int,
        historic_site_id: int,
        files: List[FileStorage],
        metadata: List[Dict[str, any]],
) -> List[SiteImage]:
    """
    Crea múltiples imágenes para un sitio histórico con metadatos adicionales

    Args:
        user: ID del usuario
        historic_site_id: ID del sitio histórico
        files: Lista de archivos FileStorage
        metadata: Lista de diccionarios con metadatos de cada imagen
                  Cada diccionario debe contener:
                  - 'description': Descripción de la imagen (opcional)
                  - 'order': Orden de visualización (opcional)

    Returns:
        Lista de SiteImage creadas

    Raises:
        ValueError: Si se excede el límite de 10 imágenes o hay inconsistencias
    """
    if len(files) > 10:
        raise ValueError("Solo se pueden subir hasta 10 imágenes por sitio.")

    if len(metadata) != len(files):
        raise ValueError("La cantidad de metadatos debe coincidir con la cantidad de archivos.")

    created_images = []

    # Ordenar archivos y metadatos según el orden especificado
    files_with_metadata = list(zip(files, metadata))
    files_with_metadata.sort(key=lambda x: x[1].get('order', 0))

    for index, (file, meta) in enumerate(files_with_metadata):
        if file and file.filename:
            # Determinar si es portada (primera imagen siempre)
            is_cover = (index == 0)

            # Obtener descripción desde metadatos
            raw_description = meta.get('description')
            if not raw_description:
                description = None
            else:
                description = raw_description.strip()
                if not description:
                    description = None

            # Validar longitud de descripción
            if description and len(description) > 200:
                description = description[:200]

            # Subir a MinIO
            result = current_app.storage.upload_file(
                file_storage=file,
                folder=f"public/historic_site/{historic_site_id}",
                validate=True,
                public=True
            )

            # Crear el registro de imagen con descripción
            image = SiteImage.create(
                user=user,
                url=result['url'],
                historic_site_id=historic_site_id,
                title=file.filename,
                description=description,
                display_order=index,
                is_cover=is_cover
            )
            created_images.append(image)

    return created_images


def process_images_from_request(user_id: int, site_id: int) -> tuple[bool, str, int]:
    """
    Procesa las imágenes subidas desde el formulario FilePond

    Args:
        user_id: ID del usuario
        site_id: ID del sitio histórico

    Returns:
        Tupla (éxito: bool, mensaje: str, cantidad: int)

    Raises:
        ValueError: Si no se subió ninguna imagen (obligatorio)
    """
    try:
        # Obtener archivos de imágenes desde el request
        uploaded_files = _get_uploaded_images_from_request(request)

        # Filtrar archivos válidos
        valid_files = [f for f in uploaded_files if f and f.filename]

        # VALIDACIÓN OBLIGATORIA: Al menos 1 imagen
        if not valid_files or len(valid_files) == 0:
            raise ValueError("No puede subirse un sitio historico sin al menos una imagen.")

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

        # Subir imágenes con metadatos usando el helper existente
        created_images = create_multiple_images_with_metadata(
            user=user_id,
            historic_site_id=site_id,
            files=valid_files,
            metadata=metadata,
        )

        return True, f"Sitio creado con {len(created_images)} imagen(es)", len(created_images)

    except ValueError as e:
        # Propagar el error de validación para que el controlador lo maneje
        raise e
    except Exception as e:
        raise Exception(f"Error inesperado al subir imágenes: {str(e)}")


def _get_uploaded_images_from_request(req):
    # Soporta 'images' y 'images[]'
    files = req.files.getlist('images')
    if not files:
        files = req.files.getlist('images[]')
    return [f for f in files if f and f.filename]


def update_site_images(user_id: int, site_id: int, request) -> tuple[bool, str]:
    """
    Actualiza las imágenes de un sitio histórico:
    - Elimina imágenes marcadas para borrar (de MinIO y BD)
    - Actualiza descripciones y orden de imágenes existentes
    - Sube nuevas imágenes
    - Asegura que la primera imagen sea siempre la portada
    - VALIDA que siempre exista al menos 1 imagen

    Args:
        user_id: ID del usuario que realiza la actualización
        site_id: ID del sitio histórico
        request: Objeto request de Flask con los datos del formulario

    Returns:
        Tupla (éxito: bool, mensaje: str)
    """
    try:
        # 1. Obtener metadatos del campo oculto
        images_metadata_json = request.form.get('images_metadata', '[]')
        try:
            images_metadata = json.loads(images_metadata_json)
        except json.JSONDecodeError:
            images_metadata = []

        # 2. Obtener IDs de imágenes a eliminar
        deleted_images_json = request.form.get('deleted_images', '[]')
        try:
            deleted_image_ids = json.loads(deleted_images_json)
        except json.JSONDecodeError:
            deleted_image_ids = []

        # 3. Contar imágenes existentes (antes de eliminar)
        current_count = SiteImage.count_by_site(site_id)

        # 4. Contar imágenes existentes que NO serán eliminadas
        existing_images_metadata = [m for m in images_metadata if m.get('id')]
        remaining_existing = len(existing_images_metadata)

        # 5. Contar nuevas imágenes a subir
        uploaded_files = _get_uploaded_images_from_request(request)
        valid_files = [f for f in uploaded_files if f and f.filename]
        new_images_count = len(valid_files)

        # 6. VALIDACIÓN: Total después de la operación debe ser >= 1
        total_after = remaining_existing + new_images_count

        if total_after < 1:
            return False, "El sitio debe tener al menos 1 imagen. No se pueden eliminar todas."

        # 7. VALIDACIÓN: No exceder el límite de 10 imágenes
        if total_after > 10:
            return False, f"Excede el límite de 10 imágenes. Total resultante: {total_after}"

        # 8. Eliminar imágenes marcadas
        deleted_count = 0
        for img_id in deleted_image_ids:
            success = _delete_image(img_id, site_id)
            if success:
                deleted_count += 1
            else:
                print(f"Advertencia: No se pudo eliminar imagen ID {img_id}")

        db.session.flush()

        # 9. Actualizar imágenes existentes (descripciones y orden)
        _update_existing_images(images_metadata, site_id)

        # 10. Subir nuevas imágenes
        uploaded_count = _upload_new_images(
            user_id=user_id,
            site_id=site_id,
            images_metadata=images_metadata,
            request=request
        )

        # 11. Asegurar que la primera imagen sea portada
        _ensure_cover_image(site_id)

        db.session.commit()

        # 12. Verificación final (por seguridad)
        final_count = SiteImage.count_by_site(site_id)
        if final_count < 1:
            db.session.rollback()
            return False, "Error: El sitio quedó sin imágenes. Operación cancelada."

        # 13. Construir mensaje de respuesta
        message_parts = []
        if deleted_count > 0:
            message_parts.append(f"{deleted_count} eliminada(s)")
        if uploaded_count > 0:
            message_parts.append(f"{uploaded_count} nueva(s)")

        if message_parts:
            detail = " - ".join(message_parts)
            return True, f"Imágenes actualizadas: {detail}. Total: {final_count}"
        else:
            return True, f"Imágenes actualizadas. Total: {final_count}"

    except ValueError as e:
        db.session.rollback()
        return False, f"Error de validación: {str(e)}"
    except Exception as e:
        db.session.rollback()
        print(f"Error en update_site_images: {e}")
        import traceback
        traceback.print_exc()
        return False, f"Error inesperado: {str(e)}"


def _delete_image(image_id: int, site_id: int) -> bool:
    """
    Elimina una imagen de MinIO y de la base de datos

    Args:
        image_id: ID de la imagen a eliminar
        site_id: ID del sitio (para validación)

    Returns:
        bool: True si se eliminó correctamente
    """
    try:
        image = SiteImage.find(int(image_id))

        if not image or image.historic_site_id != site_id:
            return False

        # Eliminar de MinIO
        try:
            current_app.storage.delete_file(file_url=image.url)
        except Exception as e:
            print(f"Error al eliminar de MinIO: {e}")
            # Continuar con eliminación de BD aunque falle MinIO

        # Eliminar de BD
        db.session.delete(image)
        return True

    except Exception as e:
        print(f"Error en _delete_image: {e}")
        return False


def _update_existing_images(images_metadata: List[Dict], site_id: int):
    """
    Actualiza descripciones, orden y estado de portada de imágenes existentes

    Args:
        images_metadata: Lista de metadatos con información actualizada
        site_id: ID del sitio
    """
    try:
        existing_images = [m for m in images_metadata if m.get('id')]

        # Ordenar por el nuevo orden antes de procesar
        existing_images.sort(key=lambda x: x.get('order', 0))

        for meta in existing_images:
            image = SiteImage.find(int(meta['id']))

            if not image or image.historic_site_id != site_id:
                continue

            order = meta.get('order', 0)
            description = meta.get('description', '').strip() or None
            is_cover = (order == 0)  # Primera imagen siempre es portada

            # Actualizar si hay cambios
            if (image.display_order != order or
                    image.description != description or
                    image.is_cover != is_cover):
                image.display_order = order
                image.description = description
                image.is_cover = is_cover
                db.session.flush()

    except Exception as e:
        print(f"Error en _update_existing_images: {e}")
        raise


def _upload_new_images(
        user_id: int,
        site_id: int,
        images_metadata: List[Dict],
        request
) -> int:
    """
    Sube nuevas imágenes al sitio

    Args:
        user_id: ID del usuario
        site_id: ID del sitio
        images_metadata: Metadatos de todas las imágenes
        request: Objeto request con los archivos

    Returns:
        int: Cantidad de imágenes subidas
    """
    try:
        # Obtener archivos válidos
        uploaded_files = _get_uploaded_images_from_request(request)
        valid_files = [f for f in uploaded_files if f and f.filename]

        if not valid_files:
            return 0

        # Validar límite de 10 imágenes totales
        current_count = SiteImage.count_by_site(site_id)
        if current_count + len(valid_files) > 10:
            raise ValueError("Excede el límite de 10 imágenes por sitio")

        uploaded_count = 0

        # Procesar cada archivo nuevo
        for idx, file in enumerate(valid_files):

            # Buscar metadatos de la nueva imagen por nombre de archivo
            new_meta = next(
                (m for m in images_metadata
                 if not m.get('id') and m.get('filename') == file.filename),
                {}
            )

            # El orden de la nueva imagen
            order = new_meta.get('order')

            # Primera imagen del sitio será portada
            is_cover = (order == 0 and current_count == 0)

            description = new_meta.get('description', '').strip() or None
            if description and len(description) > 200:
                description = description[:200]

            # Subir a MinIO
            result = current_app.storage.upload_file(
                file_storage=file,
                folder=f"public/historic_site/{site_id}",
                validate=True,
                public=True
            )

            # Crear registro en BD
            SiteImage.create(
                user=user_id,
                url=result['url'],
                historic_site_id=site_id,
                title=file.filename,
                description=description,
                display_order=order,
                is_cover=is_cover
            )

            uploaded_count += 1

        return uploaded_count

    except ValueError:
        raise
    except Exception as e:
        print(f"Error en _upload_new_images: {e}")
        raise


def _ensure_cover_image(site_id: int):
    """
    Asegura que la primera imagen (orden 0) sea la portada del sitio
    y que las demás no lo sean

    Args:
        site_id: ID del sitio histórico
    """
    try:
        images = SiteImage.find_by_site(site_id)

        if not images:
            return

        for idx, image in enumerate(images):
            should_be_cover = (idx == 0)

            if image.is_cover != should_be_cover:
                image.is_cover = should_be_cover
                db.session.flush()

    except Exception as e:
        print(f"Error en _ensure_cover_image: {e}")
        raise


def delete_site_images(site_id: int) -> tuple[bool, str]:
    """
    Elimina todas las imágenes de un sitio (útil para eliminación en cascada)

    Args:
        site_id: ID del sitio histórico

    Returns:
        Tupla (éxito: bool, mensaje: str)
    """
    try:
        images = SiteImage.find_by_site(site_id)
        deleted_count = 0

        for image in images:
            # Eliminar de MinIO
            try:
                current_app.storage.delete_file(file_url=image.url)
            except Exception as e:
                print(f"Error al eliminar imagen de MinIO: {e}")

            # Eliminar de BD
            db.session.delete(image)
            deleted_count += 1

        db.session.commit()

        return True, f"Eliminadas {deleted_count} imágenes"

    except Exception as e:
        db.session.rollback()
        return False, f"Error al eliminar imágenes: {str(e)}"


def get_site_cover_url(site_id: int) -> str | None:
    """
    Obtiene la URL de la imagen de portada de un sitio

    Args:
        site_id: ID del sitio histórico

    Returns:
        str | None: URL de la portada o None si no existe
    """
    cover_image = SiteImage.get_cover_image(site_id)
    return cover_image.url if cover_image else None


def validate_image_limit(site_id: int, new_images_count: int) -> tuple[bool, str]:
    """
    Valida que no se exceda el límite de 10 imágenes por sitio

    Args:
        site_id: ID del sitio histórico
        new_images_count: Cantidad de imágenes nuevas a agregar

    Returns:
        Tupla (válido: bool, mensaje: str)
    """
    current_count = SiteImage.count_by_site(site_id)
    total = current_count + new_images_count

    if total > 10:
        return False, f"Excede el límite: {current_count} existentes + {new_images_count} nuevas = {total} (máximo 10)"

    return True, f"OK: {total} imágenes totales"