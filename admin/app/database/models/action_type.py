from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime, select
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional

from admin.app.database.database import Base, db

class ActionType(Base):
    """Tipos de acciones del historial"""
    __tablename__ = 'action_types'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    site_histories: Mapped[List["SiteHistory"]] = relationship(
        "SiteHistory",
        back_populates="action_type_rel"
    )

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    @classmethod
    def create(cls, name: str, description: str) -> "ActionType":
        """Crea un nuevo tipo de acción"""

        action_type = cls(name=name, description=description)
        db.session.add(action_type)
        db.session.flush()
        return action_type

    @classmethod
    def find(cls, action_type_id: int) -> Optional["ActionType"]:
        """Busca un tipo de acción por su ID"""

        stmt = select(cls).where(cls.id == action_type_id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_name(cls, name: str) -> Optional["ActionType"]:
        """Busca un tipo de acción por su nombre"""

        stmt = select(cls).where(cls.name == name)
        return db.session.execute(stmt).scalar_one_or_none()

    def __repr__(self) -> str:
        return f'<ActionType {self.name}>'