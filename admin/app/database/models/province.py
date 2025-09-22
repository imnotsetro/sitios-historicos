from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, select, and_
from typing import TYPE_CHECKING

from admin.app.database.database import db, Base

if TYPE_CHECKING:
    from admin.app.database.models.city import City


class Province(Base):
    """Modelo de Provincia"""
    __tablename__ = 'provinces'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    # Relaciones
    cities: Mapped[list["City"]] = relationship(
        "City",
        back_populates="province",
        cascade="all, delete-orphan"
    )

    def __init__(self, name: str):
        self.name = name.strip()

    @classmethod
    def create(cls, name: str):
        """Crea una nueva provincia"""
        province = cls(name=name)
        db.session.add(province)
        return province

    @classmethod
    def get_or_create(cls, name: str):
        """Obtiene una provincia existente o la crea si no existe"""
        stmt = select(cls).where(cls.name.ilike(name.strip()))
        province = db.session.execute(stmt).scalar_one_or_none()

        if not province:
            province = cls.create(name=name)

        return province

    @classmethod
    def get_all(cls):
        """Obtiene todas las provincias ordenadas por nombre"""
        stmt = select(cls).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    def to_dict(self) -> dict:
        """Convierte la provincia a diccionario"""
        return {
            'id': self.id,
            'name': self.name
        }

    def __repr__(self) -> str:
        return f'<Province {self.name}>'