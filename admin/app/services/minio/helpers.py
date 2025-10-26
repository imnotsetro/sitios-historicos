from typing import List, Dict, Optional
from flask import current_app
from werkzeug.datastructures import FileStorage
from app.database.models import SiteImage


def create_multiple_images(
        user: int,
        historic_site_id: int,
        files: List[FileStorage],
        set_first_as_cover: bool = True
) -> List[SiteImage]:
    """
    Crea múltiples imágenes para un sitio histórico (versión básica sin metadatos)

    Args:
        user: ID del usuario
        historic_site_id: ID del sitio histórico
        files: Lista de archivos FileStorage
        set_first_as_cover: Si la primera imagen debe ser portada

    Returns:
        Lista de SiteImage creadas
    """
    if len(files) > 10:
        raise ValueError("Solo se pueden subir hasta 10 imágenes por sitio.")

    created_images = []

    for index, file in enumerate(files):
        # Subir a MinIO
        if file and file.filename:
            is_cover = (index == 0 and set_first_as_cover)
            result = current_app.storage.upload_file(
                file_storage=file,
                folder=f"public/historic_site/{historic_site_id}",
                validate=True,
                public=True
            )

            image = SiteImage.create(
                user=user,
                url=result['url'],
                historic_site_id=historic_site_id,
                title=file.filename,
                display_order=index,
                is_cover=is_cover
            )
            created_images.append(image)

    return created_images


def create_multiple_images_with_metadata(
        user: int,
        historic_site_id: int,
        files: List[FileStorage],
        metadata: List[Dict[str, any]],
        set_first_as_cover: bool = True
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
        set_first_as_cover: Si la primera imagen debe ser portada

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
            # Determinar si es portada
            is_cover = (index == 0 and set_first_as_cover)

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


def update_image_metadata(
        user: int,
        image_id: int,
        description: Optional[str] = None,
        display_order: Optional[int] = None,
        is_cover: Optional[bool] = None
) -> SiteImage:
    """
    Actualiza los metadatos de una imagen existente

    Args:
        user: ID del usuario
        image_id: ID de la imagen
        description: Nueva descripción (opcional)
        display_order: Nuevo orden de visualización (opcional)
        is_cover: Si debe ser portada (opcional)

    Returns:
        SiteImage actualizada

    Raises:
        ValueError: Si la imagen no existe
    """
    image = SiteImage.find(image_id)
    if not image:
        raise ValueError(f"Imagen con ID {image_id} no encontrada.")

    # Preparar datos de actualización
    update_data = {}

    if description is not None:
        description = description.strip()
        if description and len(description) > 200:
            description = description[:200]
        update_data['description'] = description if description else None

    if display_order is not None:
        update_data['display_order'] = display_order

    if is_cover is not None:
        update_data['is_cover'] = is_cover

    # Actualizar la imagen
    return image.update(user=user, **update_data)


def reorder_site_images(
        user: int,
        historic_site_id: int,
        image_ids_in_order: List[int]
) -> List[SiteImage]:
    """
    Reordena todas las imágenes de un sitio según una lista de IDs

    Args:
        user: ID del usuario
        historic_site_id: ID del sitio histórico
        image_ids_in_order: Lista de IDs de imágenes en el orden deseado

    Returns:
        Lista de SiteImage reordenadas

    Raises:
        ValueError: Si hay inconsistencias en los IDs
    """
    # Obtener todas las imágenes del sitio
    existing_images = SiteImage.find_by_site(historic_site_id)
    existing_ids = {img.id for img in existing_images}

    # Validar que todos los IDs existen
    provided_ids = set(image_ids_in_order)
    if provided_ids != existing_ids:
        raise ValueError("Los IDs proporcionados no coinciden con las imágenes del sitio.")

    # Reordenar
    updated_images = []
    for new_order, image_id in enumerate(image_ids_in_order):
        image = SiteImage.find(image_id)
        if image:
            image.update(user=user, display_order=new_order)
            updated_images.append(image)

    return updated_images


def delete_site_image(
        user: int,
        image_id: int,
        delete_from_storage: bool = True
) -> bool:
    """
    Elimina una imagen de un sitio

    Args:
        user: ID del usuario
        image_id: ID de la imagen
        delete_from_storage: Si también debe eliminarse de MinIO

    Returns:
        True si se eliminó correctamente

    Raises:
        ValueError: Si la imagen no existe
    """
    image = SiteImage.find(image_id)
    if not image:
        raise ValueError(f"Imagen con ID {image_id} no encontrada.")

    # Eliminar de MinIO si se solicita
    if delete_from_storage:
        try:
            current_app.storage.delete_file(file_url=image.url)
        except Exception as e:
            current_app.logger.warning(f"No se pudo eliminar la imagen de MinIO: {e}")

    # Eliminar del registro (esto también reordena las demás)
    image.delete()
    return True