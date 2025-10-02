from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional

from app.database.database import Base

class SiteCategory(Base):
    """Categorías de sitios históricos"""
    __tablename__ = 'site_categories'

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
        back_populates="category_rel"
    )

    @classmethod
    def get_or_create(cls, name: str) -> Optional["SiteCategory"]:
        """Busca una categoría por su nombre, si no existe la crea"""
        from sqlalchemy import select
        from app.database.database import db

        stmt = select(cls).where(cls.name == name)
        category = db.session.execute(stmt).scalar_one_or_none()
        if not category:
            category = cls(name=name)
            db.session.add(category)
            db.session.flush()
        return category

    @classmethod
    def get_all(cls,order_by: str = 'name'):
        """Obtiene todas las categorías"""
        from sqlalchemy import select
        from app.database.database import db

        order_column = getattr(cls, order_by, cls.name)
        stmt = select(cls).order_by(order_column.asc())
        return db.session.execute(stmt).scalars().all()




    @classmethod
    def find(cls, id: int) -> Optional["SiteCategory"]:
        """Busca una categoría por su ID"""
        from sqlalchemy import select
        from app.database.database import db

        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    def __init__(self, name: str):
        self.name = name

    def __repr__(self) -> str:
        return f'<SiteCategory {self.name}>'