from datetime import datetime, timezone, timedelta
from sqlalchemy import Integer, ForeignKey, Text, DateTime, select, and_, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING
import math

from app.database.database import Base, db

if TYPE_CHECKING:
    from app.database.models.historic_site import HistoricSite
    from app.database.models.user import User
    from app.database.models.action_type import ActionType


class SimplePagination:
    """Clase auxiliar para paginación"""

    def __init__(self, items, page, per_page, total):
        self.items = items
        self.page = page
        self.per_page = per_page
        self.total = total
        self.pages = math.ceil(total / per_page) if per_page > 0 else 0
        self.has_prev = page > 1
        self.has_next = page < self.pages
        self.prev_num = page - 1 if self.has_prev else None
        self.next_num = page + 1 if self.has_next else None
        self.first = (page - 1) * per_page + 1 if total > 0 else 0
        self.last = min(page * per_page, total)

    def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
        """Genera números de página para la paginación"""
        last = 0
        for num in range(1, self.pages + 1):
            if (num <= left_edge or
                    (num >= self.page - left_current and num <= self.page + right_current) or
                    num > self.pages - right_edge):
                if last + 1 != num:
                    yield None
                yield num
                last = num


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
    def get_site_history_paginated(cls, site_id: int, page: int = 1, per_page: int = 25,
                                   user_id: int = None, action_type_id: int = None,
                                   date_from: str = None, date_to: str = None):
        """
        Obtiene el historial paginado de un sitio con filtros opcionales

        Args:
            site_id: ID del sitio histórico
            page: Número de página actual
            per_page: Registros por página
            user_id: Filtro por usuario (opcional)
            action_type_id: Filtro por tipo de acción (opcional)
            date_from: Fecha desde en formato 'YYYY-MM-DD' (opcional)
            date_to: Fecha hasta en formato 'YYYY-MM-DD' (opcional)

        Returns:
            SimplePagination: Objeto con items paginados y metadatos
        """
        # Construir query base
        stmt = select(cls).where(cls.site_id == site_id)

        conditions = []

        # Aplicar filtros
        if user_id:
            conditions.append(cls.user_id == user_id)

        if action_type_id:
            conditions.append(cls.action_type_id == action_type_id)

        if date_from:
            try:
                date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
                conditions.append(cls.created_at >= date_from_obj)
            except ValueError:
                pass

        if date_to:
            try:
                date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
                # Incluir el día
                date_to_end = date_to_obj + timedelta(days=1)
                conditions.append(cls.created_at < date_to_end)
            except ValueError:
                pass

        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Ordenar por fecha descendente (más reciente primero)
        stmt = stmt.order_by(cls.created_at.desc())

        # Contar total de registros
        count_stmt = select(func.count(cls.id)).where(cls.site_id == site_id)
        if conditions:
            count_stmt = count_stmt.where(and_(*conditions))
        total = db.session.execute(count_stmt).scalar()

        # Aplicar paginación
        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        # Ejecutar query
        items = db.session.execute(stmt).scalars().all()

        # Retornar objeto de paginación
        return SimplePagination(items, page, per_page, total)

    @classmethod
    def get_action_types_for_site(cls, site_id: int):
        """
        Obtiene los tipos de acción únicos que se han registrado para un sitio

        Args:
            site_id: ID del sitio histórico

        Returns:
            list: Lista de ActionType únicos ordenados por nombre
        """
        from app.database.models.action_type import ActionType

        stmt = (
            select(ActionType)
            .join(cls, ActionType.id == cls.action_type_id)
            .where(cls.site_id == site_id)
            .distinct()
            .order_by(ActionType.name)
        )
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_users_for_site(cls, site_id: int):
        """
        Obtiene los usuarios únicos que han modificado un sitio

        Args:
            site_id: ID del sitio histórico

        Returns:
            list: Lista de User únicos ordenados por apellido y nombre
        """
        from app.database.models.user import User

        stmt = (
            select(User)
            .join(cls, User.id == cls.user_id)
            .where(cls.site_id == site_id)
            .distinct()
            .order_by(User.last_name, User.first_name)
        )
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