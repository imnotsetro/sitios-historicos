from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, select, func
from email_validator import validate_email, EmailNotValidError

from app.database.database import db, Base


class PublicUser(Base):
    """
    Modelo de Usuario Público
    Usuarios que pueden hacer reseñas en el sistema
    """
    __tablename__ = 'public_users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    avatar: Mapped[str | None] = mapped_column(String(500), nullable=True)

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
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="public_user",
        foreign_keys="[Review.public_user_id]",
        lazy="dynamic"
    )

    favorites: Mapped[list["Favorite"]] = relationship(
        "Favorite",
        back_populates="public_user",
    )

    def __init__(self, name: str, email: str, avatar: str | None = None):
        self.name = name.strip()
        self.email = self.validate_and_normalize_email(email)
        self.avatar = avatar.strip() if avatar and avatar.strip() else None

    @staticmethod
    def validate_and_normalize_email(email: str) -> str:
        """Valida y normaliza un email"""
        if not email:
            raise ValueError("El email es requerido")
        try:
            validated = validate_email(email.strip())
            return validated.email.lower()
        except EmailNotValidError as e:
            raise ValueError(f"Email inválido: {str(e)}")

    @classmethod
    def create(cls, name: str, email: str, avatar: str | None = None):
        """Crea y guarda un nuevo usuario público"""
        # Verificar que el email no exista
        existing = cls.find_by_email(email)
        if existing:
            raise ValueError(f"Ya existe un usuario público con el email {email}")

        public_user = cls(name=name, email=email, avatar=avatar)
        db.session.add(public_user)
        db.session.commit()
        return public_user

    @classmethod
    def find_by_id(cls, id: int):
        """Busca un usuario público por ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_email(cls, email: str):
        """Busca un usuario público por email"""
        stmt = select(cls).where(cls.email == email.lower())
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def get_all(cls, page: int = 1, per_page: int = 25):
        """Obtiene todos los usuarios públicos paginados"""
        stmt = select(cls).order_by(cls.created_at.desc())

        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        return db.session.execute(stmt).scalars().all()

    @classmethod
    def search(cls, name: str | None = None, email: str | None = None,
               page: int = 1, per_page: int = 25):
        """Busca usuarios públicos por nombre o email"""
        stmt = select(cls)

        conditions = []
        if name:
            conditions.append(cls.name.ilike(f"%{name.strip()}%"))

        if email:
            conditions.append(cls.email.ilike(f"%{email.strip()}%"))

        if conditions:
            from sqlalchemy import or_
            stmt = stmt.where(or_(*conditions))

        stmt = stmt.order_by(cls.created_at.desc())

        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        return db.session.execute(stmt).scalars().all()

    def update(self, name: str | None = None, email: str | None = None,
               avatar: str | None = None):
        """Actualiza un usuario público"""
        if name is not None:
            self.name = name.strip()

        if email is not None:
            # Verificar que el nuevo email no esté en uso por otro usuario
            existing = self.find_by_email(email)
            if existing and existing.id != self.id:
                raise ValueError(f"El email {email} ya está en uso")
            self.email = self.validate_and_normalize_email(email)

        if avatar is not None:
            self.avatar = avatar.strip() if avatar and avatar.strip() else None

        db.session.commit()
        return self

    def delete(self):
        """Elimina un usuario público"""
        db.session.delete(self)
        db.session.commit()

    def get_reviews_count(self) -> int:
        """Retorna el total de reseñas del usuario"""
        from app.database.models.review import Review
        stmt = select(func.count(Review.id)).where(Review.public_user_id == self.id)
        return db.session.execute(stmt).scalar() or 0

    def get_accepted_reviews_count(self) -> int:
        """Retorna el total de reseñas aceptadas del usuario"""
        from app.database.models.review import Review
        from app.database.models.review_status import ReviewStatus

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return 0

        from sqlalchemy import and_
        stmt = select(func.count(Review.id)).where(
            and_(
                Review.public_user_id == self.id,
                Review.status_id == accepted_status.id
            )
        )
        return db.session.execute(stmt).scalar() or 0

    def get_average_rating(self) -> float | None:
        """Retorna el promedio de calificaciones de las reseñas aceptadas del usuario"""
        from app.database.models.review import Review
        from app.database.models.review_status import ReviewStatus

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return None

        from sqlalchemy import and_
        stmt = select(func.avg(Review.rating)).where(
            and_(
                Review.public_user_id == self.id,
                Review.status_id == accepted_status.id
            )
        )
        result = db.session.execute(stmt).scalar()
        return float(result) if result is not None else None

    # Métodos de favoritos
    def add_favorite(self, historic_site_id: int):
        """Agrega un sitio a favoritos del usuario"""
        from app.database.models.favorite import Favorite
        return Favorite.add_favorite(self.id, historic_site_id)

    def remove_favorite(self, historic_site_id: int):
        """Remueve un sitio de favoritos del usuario"""
        from app.database.models.favorite import Favorite
        return Favorite.remove_favorite(self.id, historic_site_id)

    def is_favorite(self, historic_site_id: int) -> bool:
        """Verifica si un sitio es favorito del usuario"""
        from app.database.models.favorite import Favorite
        return Favorite.find_favorite(self.id, historic_site_id) is not None

    def get_favorites(self, page: int = 1, per_page: int = 25):
        """Obtiene los favoritos del usuario paginados"""
        from app.database.models.favorite import Favorite
        return Favorite.get_user_favorites(self.id, page, per_page)

    def get_favorites_count(self) -> int:
        """Retorna el total de favoritos del usuario"""
        from app.database.models.favorite import Favorite
        return Favorite.count_user_favorites(self.id)

    def to_dict(self) -> dict:
        """Convierte el usuario público a diccionario"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'avatar': self.avatar,
            'reviews_count': self.get_reviews_count(),
            'accepted_reviews_count': self.get_accepted_reviews_count(),
            'average_rating': self.get_average_rating(),
            'favorites_count': self.get_favorites_count(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self) -> str:
        return f'<PublicUser {self.name} ({self.email})>'