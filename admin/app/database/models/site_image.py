from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy import String, Integer, DateTime, ForeignKey, select, Boolean, and_

from app.database.database import db, Base


class SiteImage(Base):
    """
    Modelo de Imagen de Sitio Histórico
    Un sitio puede tener un máximo de 10 imágenes
    """
    __tablename__ = 'site_images'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    title: Mapped[str | None] = mapped_column(String(32), nullable=False)
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_cover: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Foreign Keys
    historic_site_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('historic_sites.id'),
        nullable=False,
        index=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    historic_site: Mapped["HistoricSite"] = relationship("HistoricSite", back_populates="images")

    def __init__(self, url: str, historic_site_id: int, title: str | None = None, description: str | None = None,
                 display_order: int = 0, is_cover: bool = False):
        self.url = self._validate_url(url)
        self.title = self._validate_title(title)
        self.description = self._validate_description(description)
        self.historic_site_id = historic_site_id
        self.display_order = display_order
        self.is_cover = is_cover

    @staticmethod
    def _validate_url(url: str) -> str:
        """Valida que la URL no esté vacía"""
        if not url or not url.strip():
            raise ValueError("La URL de la imagen es requerida")
        return url.strip()

    @staticmethod
    def _validate_description(description: str | None) -> str | None:
        """Valida que la descripción no exceda los 200 caracteres"""
        if description is None or not description.strip():
            return None

        description = description.strip()
        if len(description) > 200:
            raise ValueError("La descripción no puede exceder los 200 caracteres")

        return description

    @staticmethod
    def _validate_title(title: str | None) -> str | None:
        """Valida que el título no exceda los 32 caracteres"""
        if title is None or not title.strip():
            return None

        title = title.strip()
        if len(title) > 200:
            raise ValueError("El título no puede exceder los 32 caracteres")

        return title

    @classmethod
    def create(cls, user, url: str, historic_site_id: int, title: str | None = None, description: str | None = None,
               display_order: int | None = None, is_cover: bool = False):
        """Crea y guarda una nueva imagen"""
        # Resolver el user_id
        from app.database.models.user import User
        if isinstance(user, int):
            user = User.find_by_id(user)
        elif isinstance(user, User):
            pass
        else:
            raise ValueError("El usuario debe ser una instancia de User o un ID entero")

        image = cls(
            url=url,
            historic_site_id=historic_site_id,
            title=title,
            description=description,
            display_order=display_order,
            is_cover=is_cover
        )

        from app.database.models.action_type import ActionType
        from app.database.models.site_history import SiteHistory

        # Buscar o crear ActionType
        action_type = ActionType.find_by_name('image_added')
        if not action_type:
            action_type = ActionType.create(
                name='image_added',
                description=f"Agregada imagen"
            )

        # Crear SiteHistory
        SiteHistory.create(
            site_id=historic_site_id,
            user_id=user.id,
            action_type_id=action_type.id,
            description=f"'URL: {url}' - 'Titulo: {title}' - 'Descripcion: {description}' - 'Portada: {is_cover}' - 'Orden: {display_order}'"
        )

        db.session.add(image)
        db.session.commit()
        return image

    @classmethod
    def update_or_create(cls, user, id: int | None, url: str, historic_site_id: int, title: str | None = None,
               description: str | None = None, display_order: int | None = None, is_cover: bool = False):
        """Actualiza una imagen si existe, o crea una nueva si no"""
        # Resolver el user_id
        from app.database.models.user import User
        if isinstance(user, int):
            user = User.find_by_id(user)
        elif isinstance(user, User):
            pass
        else:
            raise ValueError("El usuario debe ser una instancia de User o un ID entero")

        if id is not None:
            image = cls.find(id)
            if image:
                return image.update(
                    user=user,
                    url=url,
                    title=title,
                    description=description,
                    display_order=display_order,
                    is_cover=is_cover
                )

        return cls.create(
            user=user,
            url=url,
            historic_site_id=historic_site_id,
            title=title,
            description=description,
            display_order=display_order,
            is_cover=is_cover
        )

    @classmethod
    def find(cls, id: int):
        """Busca una imagen por ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_site(cls, historic_site_id: int):
        """Obtiene todas las imágenes de un sitio ordenadas por display_order"""
        stmt = select(cls).where(
            cls.historic_site_id == historic_site_id
        ).order_by(cls.display_order, cls.id)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def count_by_site(cls, historic_site_id: int) -> int:
        """Cuenta cuántas imágenes tiene un sitio"""
        from sqlalchemy import func
        stmt = select(func.count(cls.id)).where(cls.historic_site_id == historic_site_id)
        return db.session.execute(stmt).scalar() or 0

    @classmethod
    def get_cover_image(cls, historic_site_id: int):
        """Obtiene la imagen de portada de un sitio"""
        stmt = select(cls).where(
            and_(
                cls.historic_site_id == historic_site_id,
                cls.is_cover == True
            )
        )
        return db.session.execute(stmt).scalar_one_or_none()

    @staticmethod
    def _unset_all_covers(historic_site_id: int):
        images = SiteImage.find_by_site(historic_site_id)
        for img in images:
            if img.is_cover:
                img.is_cover = False
        db.session.flush()

    def update(self, user, url: str | None = None, title: str | None = None,
               description: str | None = None, display_order: int | None = None,
               is_cover: bool | None = None):
        """
        Actualiza una imagen

        Args:
            user: Usuario que realiza la actualización (User o int)
            url: Nueva URL de la imagen
            title: Nuevo título de la imagen
            description: Nueva descripción de la imagen
            display_order: Nuevo orden de visualización
            is_cover: Si la imagen es portada

        Returns:
            SiteImage: La instancia actualizada
        """
        from app.database.models.user import User
        if isinstance(user, int):
            user = User.find_by_id(user)
        elif isinstance(user, User):
            pass
        else:
            raise ValueError("El usuario debe ser una instancia de User o un ID entero")

        # Actualizar URL
        if url is not None:
            old_url = self.url
            self.url = self._validate_url(url)

            if old_url != self.url:
                from app.database.models.action_type import ActionType
                from app.database.models.site_history import SiteHistory

                action_type = ActionType.find_by_name('image_updated')
                if not action_type:
                    action_type = ActionType.create(
                        name='image_updated',
                        description=f"Imagen actualizada"
                    )

                SiteHistory.create(
                    site_id=self.historic_site_id,
                    user_id=user.id,
                    action_type_id=action_type.id,
                    description=f"URL cambiada de '{old_url}' a '{self.url}'"
                )

        # Actualizar título
        if title is not None:
            old_title = self.title
            self.title = self._validate_title(title)

            if old_title != self.title:
                from app.database.models.action_type import ActionType
                from app.database.models.site_history import SiteHistory

                action_type = ActionType.find_by_name('image_updated')
                if not action_type:
                    action_type = ActionType.create(
                        name='image_updated',
                        description=f"Imagen actualizada"
                    )

                SiteHistory.create(
                    site_id=self.historic_site_id,
                    user_id=user.id,
                    action_type_id=action_type.id,
                    description=f"Título cambiado de '{old_title}' a '{self.title}'"
                )

        # Actualizar descripción
        if description is not None:
            old_description = self.description
            self.description = self._validate_description(description)

            if old_description != self.description:
                from app.database.models.action_type import ActionType
                from app.database.models.site_history import SiteHistory

                action_type = ActionType.find_by_name('image_updated')
                if not action_type:
                    action_type = ActionType.create(
                        name='image_updated',
                        description=f"Imagen actualizada"
                    )

                SiteHistory.create(
                    site_id=self.historic_site_id,
                    user_id=user.id,
                    action_type_id=action_type.id,
                    description=f"Descripción cambiada de '{old_description}' a '{self.description}'"
                )

        # Actualizar orden de visualización
        if display_order is not None:
            old_order = self.display_order
            self.display_order = display_order

            if old_order != self.display_order:
                from app.database.models.action_type import ActionType
                from app.database.models.site_history import SiteHistory

                action_type = ActionType.find_by_name('image_updated')
                if not action_type:
                    action_type = ActionType.create(
                        name='image_updated',
                        description=f"Imagen actualizada"
                    )

                SiteHistory.create(
                    site_id=self.historic_site_id,
                    user_id=user.id,
                    action_type_id=action_type.id,
                    description=f"Orden de visualización cambiado de '{old_order}' a '{self.display_order}'"
                )

        # Actualizar estado de portada
        if is_cover is not None:
            old_is_cover = self.is_cover
            self.is_cover = is_cover

            if old_is_cover != self.is_cover and self.is_cover:
                from app.database.models.action_type import ActionType
                from app.database.models.site_history import SiteHistory

                action_type = ActionType.find_by_name('image_updated')
                if not action_type:
                    action_type = ActionType.create(
                        name='image_updated',
                        description=f"Imagen actualizada"
                    )

                SiteHistory.create(
                    site_id=self.historic_site_id,
                    user_id=user.id,
                    action_type_id=action_type.id,
                    description=f"Imagen marcada como portada"
                )

        db.session.commit()
        return self

    def set_as_cover(self):
        """Marca esta imagen como portada del sitio"""
        self._unset_all_covers(self.historic_site_id)
        self.is_cover = True
        db.session.commit()
        return self

    def reorder(self, new_order: int):
        """Cambia el orden de visualización de la imagen"""
        # Validar que el nuevo orden sea válido
        image_count = self.count_by_site(self.historic_site_id)
        if new_order < 0 or new_order >= image_count:
            raise ValueError(f"El orden debe estar entre 0 y {image_count - 1}")

        # Obtener todas las imágenes del sitio
        images = self.find_by_site(self.historic_site_id)

        # Remover la imagen actual de su posición
        current_index = None
        for i, img in enumerate(images):
            if img.id == self.id:
                current_index = i
                break

        if current_index is None:
            raise ValueError("Imagen no encontrada en la lista")

        # Reordenar
        images.pop(current_index)
        images.insert(new_order, self)

        # Actualizar display_order de todas las imágenes
        for i, img in enumerate(images):
            img.display_order = i

        db.session.commit()
        return self

    def delete(self):
        """Elimina una imagen y reordena las demás"""
        historic_site_id = self.historic_site_id
        was_cover = self.is_cover

        db.session.delete(self)
        db.session.flush()

        # Reordenar las imágenes restantes
        remaining_images = self.find_by_site(historic_site_id)
        for i, img in enumerate(remaining_images):
            img.display_order = i

        # Si era la portada, asignar la primera imagen como nueva portada
        if was_cover and remaining_images:
            remaining_images[0].is_cover = True

        db.session.commit()

    def to_dict(self) -> dict:
        """Convierte la imagen a diccionario"""
        return {
            'id': self.id,
            'url': self.url,
            'description': self.description,
            'display_order': self.display_order,
            'is_cover': self.is_cover,
            'historic_site_id': self.historic_site_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self) -> str:
        cover_str = " [COVER]" if self.is_cover else ""
        return f'<SiteImage {self.id} - Order: {self.display_order}{cover_str}>'