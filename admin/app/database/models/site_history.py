# models/site_history.py
from datetime import datetime, timezone
from sqlalchemy import Integer, ForeignKey, Text, DateTime, select
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING

from admin.app.database.database import Base, db

if TYPE_CHECKING:
    from admin.app.database.models.historic_site import HistoricSite
    from admin.app.database.models.user import User
    from admin.app.database.models.action_type import ActionType


class SiteHistory(Base):
    """Modelo para el historial de modificaciones de sitios"""
    __tablename__ = 'site_history'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_id: Mapped[int] = mapped_column(Integer, ForeignKey('historic_sites.id'), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    action_type_id: Mapped[int] = mapped_column(Integer, ForeignKey('action_types.id'), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    site: Mapped["HistoricSite"] = relationship("HistoricSite", back_populates="history")
    user: Mapped["User"] = relationship("User", back_populates="site_modifications")
    action_type_rel: Mapped["ActionType"] = relationship("ActionType", back_populates="site_histories")

    @property
    def action_type(self):
        """Compatibilidad: retorna el nombre del tipo de acción"""
        return self.action_type_rel.name if self.action_type_rel else None

    @classmethod
    def create(cls, site_id: int, user_id: int, action_type_id: int,
               description: str = None):
        """Crea una nueva entrada de historial"""
        history = cls(site_id=site_id, user_id=user_id,
                      action_type_id=action_type_id, description=description)
        db.session.add(history)
        db.session.flush()
        return history

    @classmethod
    def get_site_history(cls, site_id: int, limit: int = None):
        """Obtiene el historial de un sitio específico"""
        stmt = select(cls).where(cls.site_id == site_id).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_user_modifications(cls, user_id: int, limit: int = None):
        """Obtiene las modificaciones de un usuario específico"""
        stmt = select(cls).where(cls.user_id == user_id).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_recent_activity(cls, days: int = 7):
        """Obtiene actividad reciente del sistema"""
        from datetime import timedelta
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

        stmt = (
            select(cls)
            .where(cls.created_at >= cutoff_date)
            .order_by(cls.created_at.desc())
        )
        return db.session.execute(stmt).scalars().all()

    def to_dict(self) -> dict:
        """Convierte el historial a diccionario"""
        return {
            'id': self.id,
            'site_id': self.site_id,
            'site_name': self.site.name if self.site else None,
            'user_id': self.user_id,
            'user_name': self.user.get_full_name() if self.user else None,
            'action_type_id': self.action_type_id,
            'action_type': self.action_type,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self) -> str:
        action_name = self.action_type if self.action_type else f"ActionType#{self.action_type_id}"
        user_email = self.user.email if self.user else f"User#{self.user_id}"
        return f'<SiteHistory {action_name} by {user_email}>'