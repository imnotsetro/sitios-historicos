from datetime import datetime, timezone
from typing import Optional, Any
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime, Text, ForeignKey, select

from app.database.database import db, Base  # ✅ Cambiar de ..db a ..database y agregar Base

class FeatureFlag(Base):
    """
    Modelo para Feature Flags del sistema
    """
    __tablename__ = 'feature_flags'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(255))
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    maintenance_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Auditoría
    last_modified_by_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('users.id'),
                                                               nullable=True)  # ✅ Agregar Optional
    last_modified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # Relaciones
    last_modified_by: Mapped[Optional["User"]] = relationship("User")

    def __init__(self, name: str, title: str, description: str,
                 maintenance_message: str = None, is_enabled: bool = False):
        self.name = name
        self.title = title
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
        db.session.commit()

    @classmethod
    def find(cls, id: int):
        """Busca un feature flag por su ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def create(cls, name: str, title: str, description: str,
               maintenance_message: str = None, is_enabled: bool = False):
        """Crea un nuevo feature flag"""
        flag = cls(name=name, title=title, description=description,
                   maintenance_message=maintenance_message, is_enabled=is_enabled)
        db.session.add(flag)
        db.session.flush()
        return flag

    @classmethod
    def is_flag_enabled(cls, name: str) -> bool:
        """Verifica si un flag está habilitado"""
        flag = db.session.execute(
            select(cls).where(cls.name == name)
        ).scalar_one_or_none()
        return flag.is_enabled if flag else False

    @classmethod
    def get_maintenance_message(cls, name: str) -> Optional[str]:
        """Obtiene el mensaje de mantenimiento de un flag"""
        flag = db.session.execute(
            select(cls).where(cls.name == name)
        ).scalar_one_or_none()
        return flag.maintenance_message if flag and flag.is_enabled else None

    @classmethod
    def get_flag_by_name(cls, name: str):
        """Obtiene un flag por su nombre"""
        return db.session.execute(
            select(cls).where(cls.name == name)
        ).scalar_one_or_none()

    @classmethod
    def get_all_flags(cls, enabled_only: bool = False):
        """Obtiene todos los flags"""
        stmt = select(cls)
        if enabled_only:
            stmt = stmt.where(cls.is_enabled == True)
        stmt = stmt.order_by(cls.title.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_enabled_flags(cls):
        """Obtiene solo los flags habilitados"""
        stmt = select(cls).where(cls.is_enabled == True).order_by(cls.title.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_disabled_flags(cls):
        """Obtiene solo los flags deshabilitados"""
        stmt = select(cls).where(cls.is_enabled == False).order_by(cls.title.asc())
        return db.session.execute(stmt).scalars().all()

    def enable(self, user, maintenance_message: str):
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
            'title': self.title,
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
        return f'<FeatureFlag {self.name}: {"ON" if self.is_enabled else "OFF"}>'