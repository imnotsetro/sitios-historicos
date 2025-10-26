from typing import List
from flask import current_app
from werkzeug.datastructures import FileStorage
from app.database.models import SiteImage
from app.database.seeds import create_site_images


def create_multiple_images(
        user: int,
        historic_site_id: int,
        files: List[FileStorage],
        set_first_as_cover: bool = True
) -> List[SiteImage]:
    """"Crea multiples imagenes para un sitio historico"""

    if len(files) > 10:
        raise ValueError("Solo se pueden subir hasta 10 imágenes por sitio.")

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

            SiteImage.create(
                user=user,
                url=result['url'],
                historic_site_id=historic_site_id,
                title=file.filename,
                display_order=index,
                is_cover=is_cover
            )

