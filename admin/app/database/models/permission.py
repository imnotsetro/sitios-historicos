from datetime import datetime, timezone

from sqlalchemy import Integer, String, DateTime, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from admin.app.database.database import Base, db


class Permission(Base):
    """
    Modelo de Permisos del sistema
    Implementa el patrón modulo_acción
    """
    __tablename__ = 'permissions'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relación con roles
    roles: Mapped[list["Role"]] = relationship(
        "Role",
        secondary="role_permissions",
        back_populates="permissions"
    )

    @classmethod
    def find(cls, id: int):
        """Busca un permiso por su ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    def __repr__(self) -> str:
        return f'<Permission {self.name}>'