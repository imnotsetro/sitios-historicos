from datetime import datetime, timezone
from typing import Optional, Any
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime, Text, ForeignKey, select

from ..database import db, Base  # ✅ Cambiar de ..db a ..database y agregar Base


class FeatureFlag(Base):  # ✅ Cambiar de db.Model a Base
    """
    Modelo para Feature Flags del sistema
    """
    __tablename__ = 'feature_flags'

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # ✅ Corregir tipo de int a str
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    maintenance_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # ✅ Agregar Optional

    # Auditoría
    last_modified_by_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('users.id'),
                                                               nullable=True)  # ✅ Agregar Optional
    last_modified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    last_modified_by: Mapped[Optional["User"]] = relationship("User")  # ✅ Agregar Optional

    def __init__(self, id: str, name: str, description: str,
                 is_enabled: bool = False, maintenance_message: str = None):
        self.id = id
        self.name = name
        self.description = description
        self.is_enabled = is_enabled
        self.maintenance_message = maintenance_message

    def toggle(self, user, maintenance_message: str = None):
        """Cambia el estado del flag"""
        self.is_enabled = not self.is_enabled
        if maintenance_message:
            self.maintenance_message = maintenance_message
        self.last_modified_by_id = user.id
        self.last_modified_at = datetime.now(timezone.utc)

    @classmethod
    def is_flag_enabled(cls, flag_id: str) -> bool:
        """✅ Verifica si un flag está habilitado - SQLAlchemy 2.0+"""
        flag = db.session.get(cls, flag_id)
        return flag.is_enabled if flag else False

    @classmethod
    def get_maintenance_message(cls, flag_id: str) -> Optional[str]:
        """✅ Obtiene el mensaje de mantenimiento de un flag - SQLAlchemy 2.0+"""
        flag = db.session.get(cls, flag_id)
        return flag.maintenance_message if flag and flag.is_enabled else None

    @classmethod
    def get_flag(cls, flag_id: str):
        """✅ Obtiene un flag por ID - SQLAlchemy 2.0+"""
        return db.session.get(cls, flag_id)

    @classmethod
    def get_all_flags(cls, enabled_only: bool = False):
        """✅ Obtiene todos los flags - SQLAlchemy 2.0+"""
        stmt = select(cls)
        if enabled_only:
            stmt = stmt.where(cls.is_enabled == True)
        stmt = stmt.order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_enabled_flags(cls):
        """✅ Obtiene solo los flags habilitados - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.is_enabled == True).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_disabled_flags(cls):
        """✅ Obtiene solo los flags deshabilitados - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.is_enabled == False).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def count_flags(cls):
        """✅ Cuenta flags por estado - SQLAlchemy 2.0+"""
        enabled_stmt = select(db.func.count(cls.id)).where(cls.is_enabled == True)
        disabled_stmt = select(db.func.count(cls.id)).where(cls.is_enabled == False)

        enabled_count = db.session.execute(enabled_stmt).scalar()
        disabled_count = db.session.execute(disabled_stmt).scalar()

        return {
            'enabled': enabled_count,
            'disabled': disabled_count,
            'total': enabled_count + disabled_count
        }

    @classmethod
    def search_flags(cls, name: str = None, enabled: bool = None):
        """✅ Búsqueda de flags - SQLAlchemy 2.0+"""
        stmt = select(cls)
        conditions = []

        if name:
            conditions.append(cls.name.ilike(f'%{name.strip()}%'))

        if enabled is not None:
            conditions.append(cls.is_enabled == enabled)

        if conditions:
            from sqlalchemy import and_
            stmt = stmt.where(and_(*conditions))

        stmt = stmt.order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_maintenance_flags(cls):
        """✅ Obtiene flags de mantenimiento habilitados - SQLAlchemy 2.0+"""
        stmt = (
            select(cls)
            .where(
                cls.is_enabled == True,
                cls.id.like('%maintenance%')
            )
            .order_by(cls.name.asc())
        )
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def bulk_toggle(cls, flag_ids: list, enabled: bool, user):
        """✅ Cambia múltiples flags a la vez - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.id.in_(flag_ids))
        flags = db.session.execute(stmt).scalars().all()

        for flag in flags:
            flag.is_enabled = enabled
            flag.last_modified_by_id = user.id
            flag.last_modified_at = datetime.now(timezone.utc)

        return len(flags)

    def enable(self, user, maintenance_message: str = None):
        """Habilita el flag"""
        self.is_enabled = True
        if maintenance_message:
            self.maintenance_message = maintenance_message
        self.last_modified_by_id = user.id
        self.last_modified_at = datetime.now(timezone.utc)

    def disable(self, user):
        """Deshabilita el flag"""
        self.is_enabled = False
        self.last_modified_by_id = user.id
        self.last_modified_at = datetime.now(timezone.utc)

    def update_message(self, user, message: str):
        """Actualiza el mensaje de mantenimiento"""
        self.maintenance_message = message
        self.last_modified_by_id = user.id
        self.last_modified_at = datetime.now(timezone.utc)

    def to_dict(self, include_relations: bool = False) -> dict:
        """Convierte el flag a diccionario"""
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'is_enabled': self.is_enabled,
            'maintenance_message': self.maintenance_message,
            'created_at': self.created_at.isoformat(),
            'last_modified_at': self.last_modified_at.isoformat()
        }

        if include_relations and self.last_modified_by:
            data['last_modified_by'] = {
                'id': self.last_modified_by.id,
                'email': self.last_modified_by.email,
                'full_name': self.last_modified_by.get_full_name()
            }

        return data

    def __repr__(self) -> str:
        return f'<FeatureFlag {self.id}: {"ON" if self.is_enabled else "OFF"}>'