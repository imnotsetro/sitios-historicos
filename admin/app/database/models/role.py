from datetime import datetime, timezone

from sqlalchemy import Integer, String, DateTime, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from admin.app.database.database import Base, db


class Role(Base):  # ✅ Usar Base en lugar de db.Model
    """
    Modelo de Roles del sistema
    """
    __tablename__ = 'roles'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    permissions: Mapped[list["Permission"]] = relationship(
        "Permission",
        secondary="role_permissions",
        back_populates="roles"
    )
    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="role"
    )

    @classmethod
    def find(cls, id: int):
        """Busca un rol por su ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def all(cls):
        """Devuelve todos los roles como lista de instancias Role"""
        stmt = select(cls).order_by(cls.id)
        return db.session.execute(stmt).scalars().all()

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    def has_permission(self, permission_name: str) -> bool:
        """Verifica si el rol tiene un permiso específico"""
        return any(p.name == permission_name for p in self.permissions)

    def add_permission(self, permission):
        """Añade un permiso al rol si no lo tiene ya"""
        if permission not in self.permissions:
            self.permissions.append(permission)

    def remove_permission(self, permission):
        """Remueve un permiso del rol"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def __repr__(self) -> str:
        return f'<Role {self.name}>'

