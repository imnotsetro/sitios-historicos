from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, select, and_, Enum
from werkzeug.security import generate_password_hash, check_password_hash
from email_validator import validate_email, EmailNotValidError

from admin.app.database.models.role import Role
from admin.app.database.database import db, Base  # Importar Base también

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

    # ✅ REMOVIDO: last_modified_sites ya no es necesario
    # El "last modified by" ahora se calcula dinámicamente desde site_history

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
    def create(cls, email: str, first_name: str, last_name: str, password: str,
               role_id: int, is_active: bool = True, is_system_admin: bool = False):
        """Crea y guarda un nuevo usuario en la base de datos"""
        user = cls(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
            role_id=role_id,
            is_active=is_active,
            is_system_admin=is_system_admin
        )
        db.session.add(user)
        db.session.commit()
        return user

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