from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, select, and_, Enum
from werkzeug.security import generate_password_hash, check_password_hash
from email_validator import validate_email, EmailNotValidError

from ..database import db, Base  # Importar Base también
from .associations import role_permissions


class Permission(Base):  # ✅ Usar Base en lugar de db.Model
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
        secondary=role_permissions,
        back_populates="permissions"
    )

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    def __repr__(self) -> str:
        return f'<Permission {self.name}>'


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
        secondary=role_permissions,
        back_populates="roles"
    )
    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="role"
    )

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


class User(Base):  # ✅ Usar Base en lugar de db.Model
    """
    Modelo de Usuario del sistema
    """
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_system_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relación con rol (muchos usuarios a un rol)
    role_id: Mapped[int] = mapped_column(Integer, ForeignKey('roles.id'), nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    role: Mapped["Role"] = relationship("Role", back_populates="users")

    # Relaciones con sitios históricos
    created_sites: Mapped[list["HistoricSite"]] = relationship(
        "HistoricSite",
        foreign_keys="HistoricSite.created_by_id",
        back_populates="created_by"
    )

    last_modified_sites: Mapped[list["HistoricSite"]] = relationship(
        "HistoricSite",
        foreign_keys="HistoricSite.last_modified_by_id",
        back_populates="last_modified_by"
    )

    site_modifications: Mapped[list["SiteHistory"]] = relationship(
        "SiteHistory",
        back_populates="user"
    )

    def __init__(self, email: str, first_name: str, last_name: str, password: str,
                 role_id: int, is_active: bool = True, is_system_admin: bool = False):
        self.email = self.validate_and_normalize_email(email)
        self.first_name = first_name.strip().lower().capitalize()
        self.last_name = last_name.strip().lower().capitalize()
        self.set_password(password)
        self.role_id = role_id
        self.is_active = is_active
        self.is_system_admin = is_system_admin

    def set_password(self, password: str) -> None:
        """Establece la contraseña del usuario (encriptada)"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verifica si la contraseña proporcionada es correcta"""
        return check_password_hash(self.password_hash, password)

    @staticmethod
    def validate_and_normalize_email(email: str) -> str:
        """Valida y normaliza un email"""
        if not email:
            raise ValueError("El email es requerido")
        try:
            validated = validate_email(email.strip())
            return validated.email.lower()
        except EmailNotValidError as e:
            raise ValueError(f"Email inválido: {str(e)}")

    def has_permission(self, permission_name: str) -> bool:
        """
        Verifica si el usuario tiene un permiso específico a través de su rol
        Los System Admins tienen acceso total automáticamente

        Args:
            permission_name: Nombre del permiso a verificar

        Returns:
            bool: True si el usuario tiene el permiso, False en caso contrario
        """
        # System Admins tienen acceso total automáticamente
        if self.is_system_admin:
            return True

        if not self.role:
            return False
        return self.role.has_permission(permission_name)

    def can_be_blocked(self) -> bool:
        """
        Verifica si el usuario puede ser bloqueado
        System Admins y Administradores no pueden ser bloqueados
        """
        return not self.is_system_admin and (self.role.name.lower() != 'administrador' if self.role else True)

    def block(self) -> None:
        """Bloquea al usuario si puede ser bloqueado"""
        if self.can_be_blocked():
            self.is_blocked = True

    def get_full_name(self) -> str:
        """Retorna el nombre completo del usuario"""
        return f"{self.first_name} {self.last_name}".strip()

    def get_role_name(self) -> str:
        """Retorna el nombre del rol del usuario"""
        return self.role.name if self.role else "Sin rol"

    @classmethod
    def search_users(cls, email: str = None, is_active: bool = None,
                     role_name: str = None, page: int = 1, per_page: int = 25,
                     order_by: str = 'created_at', order_direction: str = 'desc'):
        """
        Búsqueda avanzada de usuarios con paginación nativa de Flask-SQLAlchemy
        Devuelve el objeto Pagination nativo que ya maneja la paginación automáticamente
        """
        # Construir la query base usando ORM
        stmt = select(cls).join(Role)

        # Lista de condiciones usando ORM
        conditions = []

        # Aplicar filtros usando métodos del ORM
        if email:
            conditions.append(cls.email.ilike(f'%{email.strip()}%'))
        if is_active is not None:
            conditions.append(cls.is_active == is_active)
        if role_name:
            conditions.append(Role.name == role_name)

        # Aplicar condiciones si las hay
        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Aplicar ordenamiento usando atributos del ORM
        order_column = getattr(cls, order_by, cls.created_at)
        if order_direction.lower() == 'asc':
            stmt = stmt.order_by(order_column.asc())
        else:
            stmt = stmt.order_by(order_column.desc())

        # Flask-SQLAlchemy maneja la paginación nativamente
        per_page = min(per_page, 25)
        return db.paginate(
            stmt,
            page=page,
            per_page=per_page,
            error_out=False
        )

    @classmethod
    def find_by_email(cls, email: str):
        """Busca un usuario por email"""
        stmt = select(cls).where(cls.email == email.lower())
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_id(cls, id: int):
        """Busca un usuario por email"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    def to_dict(self, include_sensitive: bool = False) -> dict:
        """Convierte el usuario a diccionario"""
        data = {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'is_active': self.is_active,
            'is_blocked': self.is_blocked,
            'is_system_admin': self.is_system_admin,
            'role_name': self.get_role_name(),
            'role_id': self.role_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_sensitive:
            data['password_hash'] = self.password_hash

        return data

    def __repr__(self) -> str:
        return f'<User {self.email}>'