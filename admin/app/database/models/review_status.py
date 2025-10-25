from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, select

from app.database.database import db, Base


class ReviewStatus(Base):
    """
    Modelo para los estados de las reseñas
    """
    __tablename__ = 'review_statuses'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="status"
    )

    def __init__(self, name: str):
        self.name = name.strip().lower()

    @classmethod
    def create(cls, name: str):
        """Crea y guarda un nuevo estado de reseña"""
        status = cls(name=name)
        db.session.add(status)
        db.session.commit()
        return status

    @classmethod
    def find_by_id(cls, id: int):
        """Busca un estado por ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_name(cls, name: str):
        """Busca un estado por nombre"""
        stmt = select(cls).where(cls.name == name.lower())
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def get_all(cls):
        """Obtiene todos los estados"""
        stmt = select(cls).order_by(cls.name)
        return db.session.execute(stmt).scalars().all()

    def to_dict(self) -> dict:
        """Convierte el estado a diccionario"""
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self) -> str:
        return f'<ReviewStatus {self.name}>'