from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, select, UniqueConstraint, Text, and_ , or_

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
        from sqlalchemy import func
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

    @classmethod
    def search_reviews(cls, text: str = None, status: str = None, site_id: int = None,
                       rating: int = None, date_from: datetime = None, date_to: datetime = None,
                       page: int = 1, per_page: int = 25,
                       order_by: str = 'created_at', order_direction: str = 'desc',include_deleted: bool = False,force_limit: bool = True, user_email: str = None  ):

        from app.database.models.public_user import PublicUser
        from app.database.models.review_status import ReviewStatus
        import math

        # Preparar execution_options
        exec_options = {"include_deleted": True} if include_deleted else {}

        stmt = select(cls)

        # Join con usuario para búsqueda por texto
        if text or user_email:
            stmt = stmt.join(PublicUser)


        conditions  = []

        if text:
            text_filter = f'%{text.strip()}%'

            conditions.append(
                or_(
                    PublicUser.email.ilike(f'%{text_filter}%'),
                    PublicUser.name.ilike(f'%{text_filter}%')
                )
            )
        # Filtro explícito por email
        if user_email:
            email_filter = f'%{user_email.strip()}%'
            conditions.append(PublicUser.email.ilike(email_filter))

        if status:
            status_obj = ReviewStatus.find_by_name(status.lower())
            if status_obj:
                conditions.append(cls.status_id == status_obj.id)

        if site_id:
            conditions.append(cls.historic_site_id == site_id)

        if rating:
            conditions.append(cls.rating == rating)

        if date_from:
            conditions.append(cls.created_at >= date_from)

        if date_to:
            conditions.append(cls.created_at <= date_to)

        if conditions:
            stmt = stmt.where(and_(*conditions))

        stmt = stmt.distinct()

        # Aplicar orden
        if order_by == 'rating':
            stmt = stmt.order_by(
                cls.rating.desc() if order_direction == 'desc' else cls.rating.asc()
            )
        else:  # default: created_at
            stmt = stmt.order_by(
                cls.created_at.desc() if order_direction == 'desc' else cls.created_at.asc()
            )


        if force_limit:
            per_page = min(per_page, 25)

        # Contar registros únicos
        from sqlalchemy import func
        count_stmt = select(func.count(func.distinct(cls.id)))

        if conditions:
            count_stmt = count_stmt.where(and_(*conditions))



        # Obtener total de resultados
        total = db.session.execute(count_stmt, execution_options=exec_options).scalar()

        offset = (page - 1) * per_page

        # Obtener página actual
        stmt = stmt.limit(per_page).offset(offset)
        itens = db.session.execute(stmt, execution_options=exec_options).scalars().all()

        class SimplePagination:
            def __init__(self, items, page, per_page, total):
                self.items = items
                self.page = page
                self.per_page = per_page
                self.total = total
                self.pages = math.ceil(total / per_page) if per_page > 0 else 0
                self.has_prev = page > 1
                self.has_next = page < self.pages
                self.prev_num = page - 1 if self.has_prev else None
                self.next_num = page + 1 if self.has_next else None
                self.first = (page - 1) * per_page + 1 if total > 0 else 0
                self.last = min(page * per_page, total)

            def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
                """Genera números de página para la paginación"""
                last = 0
                for num in range(1, self.pages + 1):
                    if (num <= left_edge or
                            (num >= self.page - left_current and num <= self.page + right_current) or
                            num > self.pages - right_edge):
                        if last + 1 != num:
                            yield None
                        yield num
                        last = num

        return SimplePagination(itens, page, per_page, total)

    def __repr__(self) -> str:
        return f'<Review {self.id} - Rating: {self.rating} - Status: {self.status.name if self.status else "N/A"}>'