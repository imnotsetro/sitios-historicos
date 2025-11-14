from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, select, UniqueConstraint, Text, and_, or_, func

from app.database.database import db, Base


class Review(Base):
    """
    Modelo de Reseña de Sitio Histórico
    Un usuario público solo puede hacer una reseña por sitio histórico
    """
    __tablename__ = 'reviews'
    __table_args__ = (
        UniqueConstraint('public_user_id', 'historic_site_id', name='unique_public_user_site_review'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    comment: Mapped[str] = mapped_column(Text, nullable=False)  # 20-1000 caracteres
    rejection_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Foreign Keys
    public_user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('public_users.id'),
        nullable=False,
        index=True
    )
    historic_site_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('historic_sites.id'),
        nullable=False,
        index=True
    )
    status_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('review_statuses.id'),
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
    public_user: Mapped["PublicUser"] = relationship("PublicUser", back_populates="reviews")
    historic_site: Mapped["HistoricSite"] = relationship("HistoricSite", back_populates="reviews")
    status: Mapped["ReviewStatus"] = relationship("ReviewStatus", back_populates="reviews")

    def __init__(self, rating: int, comment: str, public_user_id: int, historic_site_id: int, status_id: int):
        self.rating = self._validate_rating(rating)
        self.comment = self._validate_comment(comment)
        self.public_user_id = public_user_id
        self.historic_site_id = historic_site_id
        self.status_id = status_id

    @staticmethod
    def _validate_rating(rating: int) -> int:
        """Valida que la calificación esté entre 1 y 5"""
        if not isinstance(rating, int):
            raise ValueError("La calificación debe ser un número entero")
        if rating < 1 or rating > 5:
            raise ValueError("La calificación debe estar entre 1 y 5")
        return rating

    @staticmethod
    def _validate_comment(comment: str) -> str:
        """Valida que el comentario tenga entre 20 y 1000 caracteres"""
        if not comment or not comment.strip():
            raise ValueError("El comentario es requerido")

        comment = comment.strip()
        if len(comment) < 20:
            raise ValueError("El comentario debe tener al menos 20 caracteres")
        if len(comment) > 1000:
            raise ValueError("El comentario no puede exceder los 1000 caracteres")

        return comment

    @staticmethod
    def _validate_rejection_reason(reason: str | None) -> str | None:
        """Valida que el motivo de rechazo no exceda los 200 caracteres"""
        if reason is None:
            return None

        reason = reason.strip()
        if len(reason) > 200:
            raise ValueError("El motivo de rechazo no puede exceder los 200 caracteres")

        return reason if reason else None

    @classmethod
    def create(cls, rating: int, comment: str, public_user_id: int, historic_site_id: int):
        """Crea y guarda una nueva reseña"""
        from app.database.models.review_status import ReviewStatus

        # Verificar que no exista ya una reseña del usuario para este sitio
        existing = cls.find_by_user_and_site(public_user_id, historic_site_id)
        if existing:
            raise ValueError("El usuario ya tiene una reseña para este sitio histórico")

        pending_status = ReviewStatus.find_by_name('pendiente')
        if not pending_status:
            raise ValueError("Estado 'pendiente' no encontrado")

        review = cls(
            rating=rating,
            comment=comment,
            public_user_id=public_user_id,
            historic_site_id=historic_site_id,
            status_id=pending_status.id
        )
        db.session.add(review)
        db.session.commit()
        return review

    @classmethod
    def find_by_id(cls, id: int):
        """Busca una reseña por ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_user_and_site(cls, public_user_id: int, historic_site_id: int):
        """Busca una reseña de un usuario específico para un sitio específico"""
        stmt = select(cls).where(
            and_(
                cls.public_user_id == public_user_id,
                cls.historic_site_id == historic_site_id
            )
        )
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def can_user_create_review(cls, public_user_id: int, historic_site_id: int) -> tuple[bool, str]:
        """
        Verifica si un usuario puede crear una reseña

        Returns:
            Tupla (puede_crear, mensaje_error)
        """
        # Verificar si ya tiene una reseña
        existing = cls.find_by_user_and_site(public_user_id, historic_site_id)
        if existing:
            return False, "Ya tienes una reseña para este sitio"

        # Rate limit: máximo 5 reseñas por día
        today = datetime.now(timezone.utc).date()
        today_start = datetime.combine(today, datetime.min.time(), timezone.utc)

        reviews_today = db.session.execute(
            select(func.count(cls.id))
            .where(
                and_(
                    cls.public_user_id == public_user_id,
                    cls.created_at >= today_start
                )
            )
        ).scalar()

        if reviews_today >= 5:
            return False, "Has alcanzado el límite de 5 reseñas por día"

        return True, ""

    @classmethod
    def get_filtered_reviews(cls, filters: dict = None, sort_by: str = 'date',
                             sort_order: str = 'desc', page: int = 1, per_page: int = 25) -> dict:
        """
        Obtiene reseñas con filtros, ordenamiento y paginación

        Args:
            filters: Diccionario con filtros opcionales:
                - status (str): Nombre del estado ('pendiente', 'aceptada', 'rechazada')
                - site (int): ID del sitio histórico
                - rating (int): Calificación (1-5)
                - date_from (str): Fecha desde (formato 'YYYY-MM-DD')
                - date_to (str): Fecha hasta (formato 'YYYY-MM-DD')
                - user (str): Buscar por email o nombre de usuario
            sort_by: Campo para ordenar ('date' o 'rating')
            sort_order: Dirección del orden ('asc' o 'desc')
            page: Número de página
            per_page: Resultados por página

        Returns:
            Diccionario con:
                - reviews: Lista de objetos Review
                - total_reviews: Total de reseñas encontradas
                - total_pages: Total de páginas disponibles
        """
        from app.database.models.review_status import ReviewStatus
        from app.database.models.public_user import PublicUser

        filters = filters or {}

        # Query base
        stmt = select(cls)
        filter_conditions = []

        # Filtro por estado
        if filters.get('status'):
            status = ReviewStatus.find_by_name(filters['status'].lower())
            if status:
                filter_conditions.append(cls.status_id == status.id)

        # Filtro por sitio
        if filters.get('site'):
            filter_conditions.append(cls.historic_site_id == filters['site'])

        # Filtro por calificación
        if filters.get('rating'):
            filter_conditions.append(cls.rating == filters['rating'])

        # Filtro por fecha desde
        if filters.get('date_from'):
            try:
                date_from_obj = datetime.strptime(filters['date_from'], '%Y-%m-%d')
                filter_conditions.append(cls.created_at >= date_from_obj)
            except ValueError:
                pass

        # Filtro por fecha hasta
        if filters.get('date_to'):
            try:
                date_to_obj = datetime.strptime(filters['date_to'], '%Y-%m-%d')
                # Incluir el día
                date_to_obj = date_to_obj + timedelta(days=1)
                filter_conditions.append(cls.created_at < date_to_obj)
            except ValueError:
                pass

        # Filtro por usuario (busca en email y nombre del public_user)
        if filters.get('user'):
            stmt = stmt.join(cls.public_user)
            filter_conditions.append(
                or_(
                    PublicUser.email.ilike(f'%{filters["user"]}%'),
                    PublicUser.name.ilike(f'%{filters["user"]}%')
                )
            )

        # Aplicar todos los filtros
        if filter_conditions:
            stmt = stmt.where(and_(*filter_conditions))

        # Aplicar ordenamiento
        if sort_by == 'rating':
            stmt = stmt.order_by(cls.rating.asc() if sort_order == 'asc' else cls.rating.desc())
        else:  # date
            stmt = stmt.order_by(cls.created_at.asc() if sort_order == 'asc' else cls.created_at.desc())

        # Contar total de resultados
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_reviews = db.session.execute(count_stmt).scalar()

        # Aplicar paginación
        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        # Ejecutar query
        reviews = db.session.execute(stmt).scalars().all()

        # Calcular información de paginación
        total_pages = (total_reviews + per_page - 1) // per_page

        return {
            'reviews': reviews,
            'total_reviews': total_reviews,
            'total_pages': total_pages
        }

    @classmethod
    def get_all_sites_for_filter(cls):
        """
        Obtiene todos los sitios históricos ordenados por nombre
        Para usar en filtros de selección
        """
        from app.database.models.historic_site import HistoricSite

        stmt = select(HistoricSite).order_by(HistoricSite.name)
        # Primero unificamos filas duplicadas, luego sacamos los escalares
        return db.session.execute(stmt).unique().scalars().all()

    def update(self, rating: int | None = None, comment: str | None = None):
        """Actualiza una reseña"""
        if rating is not None:
            self.rating = self._validate_rating(rating)

        if comment is not None:
            self.comment = self._validate_comment(comment)

        # Resetea el estado a pendiente si se actualiza
        from app.database.models.review_status import ReviewStatus
        pending_status = ReviewStatus.find_by_name('pendiente')
        if not pending_status:
            raise ValueError("Estado 'pendiente' no encontrado")
        self.status_id = pending_status.id
        self.rejection_reason = None

        db.session.commit()
        return self

    def accept(self):
        """Acepta una reseña"""
        from app.database.models.review_status import ReviewStatus

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            raise ValueError("Estado 'aceptada' no encontrado")

        self.status_id = accepted_status.id
        self.rejection_reason = None
        db.session.commit()
        return self

    def reject(self, reason: str):
        """Rechaza una reseña con un motivo"""
        from app.database.models.review_status import ReviewStatus

        if not reason or not reason.strip():
            raise ValueError("El motivo de rechazo es requerido")

        rejected_status = ReviewStatus.find_by_name('rechazada')
        if not rejected_status:
            raise ValueError("Estado 'rechazada' no encontrado")

        self.status_id = rejected_status.id
        self.rejection_reason = self._validate_rejection_reason(reason)
        db.session.commit()
        return self

    def delete(self):
        """Elimina una reseña"""
        db.session.delete(self)
        db.session.commit()

    def is_pending(self) -> bool:
        """Verifica si la reseña está pendiente"""
        return self.status.name == 'pendiente'

    def is_accepted(self) -> bool:
        """Verifica si la reseña está aceptada"""
        return self.status.name == 'aceptada'

    def is_rejected(self) -> bool:
        """Verifica si la reseña está rechazada"""
        return self.status.name == 'rechazada'

    def get_user_name(self) -> str:
        """Retorna el nombre del usuario que hizo la reseña"""
        return self.public_user.name if self.public_user else "Usuario desconocido"

    def get_user_avatar(self) -> str | None:
        """Retorna el avatar del usuario que hizo la reseña"""
        return self.public_user.avatar if self.public_user else None

    def get_site_name(self) -> str:
        """Retorna el nombre del sitio histórico"""
        return self.historic_site.name if self.historic_site else "Sitio desconocido"

    def to_dict(self, include_relations: bool = False) -> dict:
        """Convierte la reseña a diccionario"""
        data = {
            'id': self.id,
            'rating': self.rating,
            'comment': self.comment,
            'rejection_reason': self.rejection_reason,
            'public_user_id': self.public_user_id,
            'historic_site_id': self.historic_site_id,
            'status_id': self.status_id,
            'status_name': self.status.name if self.status else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_relations:
            data['user_name'] = self.get_user_name()
            data['user_avatar'] = self.get_user_avatar()
            data['site_name'] = self.get_site_name()

        return data

    def __repr__(self) -> str:
        return f'<Review {self.id} - Rating: {self.rating} - Status: {self.status.name if self.status else "N/A"}>'