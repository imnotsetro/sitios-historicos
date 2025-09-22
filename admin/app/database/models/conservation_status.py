from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime, select, and_
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional

from admin.app.database.database import Base, db


class ConservationStatus(Base):
    """Estados de conservación de sitios históricos"""
    __tablename__ = 'conservation_statuses'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    historic_sites: Mapped[List["HistoricSite"]] = relationship(
        "HistoricSite",
        back_populates="conservation_status_rel"
    )

    @classmethod
    def get_all(cls) -> List["ConservationStatus"]:
        """Obtiene todos los estados de conservación"""
        stmt = select(cls).order_by(cls.name)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def find(cls, id: int) -> Optional["ConservationStatus"]:
        """Busca un estado de conservación por su ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def create(cls, name: str) -> "ConservationStatus":
        """Crea un nuevo estado de conservación"""
        status = cls(name=name)
        db.session.add(status)
        db.session.flush()
        return status

    @classmethod
    def get_or_create(cls, name: str) -> "ConservationStatus":
        """Busca un estado de conservación por su nombre, si no existe lo crea"""
        status = cls.get_by_name(name)
        if not status:
            status = cls.create(name=name)
        return status

    @classmethod
    def get_by_name(cls, name: str) -> Optional["ConservationStatus"]:
        """Obtiene un estado de conservación por su nombre"""
        stmt = select(cls).where(and_(cls.name == name))
        return db.session.execute(stmt).scalar_one_or_none()

    def __init__(self, name: str):
        self.name = name

    def __repr__(self) -> str:
        return f'<ConservationStatus {self.name}>'