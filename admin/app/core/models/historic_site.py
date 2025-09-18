from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, DateTime, Enum, Text, Float, ForeignKey, and_, or_, select
from sqlalchemy.ext.hybrid import hybrid_property

from ..database import db, Base  # ✅ Cambiar de ..db a ..database y agregar Base
from .enums import ConservationStatus, SiteCategory, ActionType
from .associations import site_tags


class HistoricSite(Base):  # ✅ Cambiar de db.Model a Base
    """
    Modelo principal de Sitios Históricos
    """
    __tablename__ = 'historic_sites'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    brief_description: Mapped[str] = mapped_column(String(500), nullable=False)
    full_description: Mapped[str] = mapped_column(Text, nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    province: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Coordenadas geográficas
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    # Estado y categorización
    conservation_status: Mapped[ConservationStatus] = mapped_column(
        Enum(ConservationStatus),
        nullable=False,
        index=True
    )
    inauguration_year: Mapped[int] = mapped_column(Integer, nullable=True)
    category: Mapped[SiteCategory] = mapped_column(Enum(SiteCategory), nullable=False, index=True)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Referencias a usuarios
    created_by_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    last_modified_by_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary=site_tags,
        back_populates="sites"
    )

    created_by: Mapped["User"] = relationship(
        "User",
        foreign_keys=[created_by_id],
        back_populates="created_sites"
    )

    last_modified_by: Mapped["User"] = relationship(
        "User",
        foreign_keys=[last_modified_by_id],
        back_populates="last_modified_sites"
    )

    history: Mapped[list["SiteHistory"]] = relationship(
        "SiteHistory",
        back_populates="site",
        order_by="SiteHistory.created_at.desc()"
    )

    @hybrid_property
    def coordinates(self) -> tuple:
        """Retorna las coordenadas como tupla (lat, lng)"""
        return self.latitude, self.longitude

    def add_tag(self, tag):
        """Añade un tag al sitio si no lo tiene ya"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag):
        """Remueve un tag del sitio"""
        if tag in self.tags:
            self.tags.remove(tag)

    def log_modification(self, user, action_type: ActionType, description: str = None):
        """Registra una modificación en el historial"""
        history_entry = SiteHistory(
            site_id=self.id,
            user_id=user.id,
            action_type=action_type,
            description=description
        )
        db.session.add(history_entry)

    @classmethod
    def search_sites(cls, text: str = None, city: str = None, province: str = None,
                     tags: list = None, conservation_status: ConservationStatus = None,
                     date_from: datetime = None, date_to: datetime = None,
                     is_visible: bool = None, page: int = 1, per_page: int = 25,
                     order_by: str = 'created_at', order_direction: str = 'desc'):
        """✅ Búsqueda avanzada de sitios históricos - SQLAlchemy 2.0+ y Flask-SQLAlchemy 3+"""

        # Construir la query base
        stmt = select(cls)

        # Lista de condiciones
        conditions = []

        # Filtro por texto en nombre o descripción breve
        if text:
            text_filter = f'%{text.strip()}%'
            conditions.append(
                or_(
                    cls.name.ilike(text_filter),
                    cls.brief_description.ilike(text_filter)
                )
            )

        # Filtros específicos
        if city:
            conditions.append(cls.city.ilike(f'%{city.strip()}%'))

        if province:
            conditions.append(cls.province.ilike(f'%{province.strip()}%'))

        if conservation_status:
            conditions.append(cls.conservation_status == conservation_status)

        if is_visible is not None:
            conditions.append(cls.is_visible == is_visible)

        # Filtro por rango de fechas
        if date_from:
            conditions.append(cls.created_at >= date_from)

        if date_to:
            conditions.append(cls.created_at <= date_to)

        # Filtro por tags
        if tags:
            from .tag import Tag
            for tag in tags:
                if isinstance(tag, str):
                    # Join con tags para filtrar por nombre
                    stmt = stmt.join(cls.tags).where(Tag.name == tag)
                else:
                    # Si es una instancia de Tag, filtrar por el objeto
                    conditions.append(cls.tags.contains(tag))

        # Aplicar condiciones si las hay
        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Aplicar ordenamiento
        order_column = getattr(cls, order_by, cls.created_at)
        if order_direction.lower() == 'asc':
            stmt = stmt.order_by(order_column.asc())
        else:
            stmt = stmt.order_by(order_column.desc())

        # Limitar registros por página
        per_page = min(per_page, 25)

        # ✅ Flask-SQLAlchemy 3+ sintaxis para paginación
        return db.paginate(
            stmt,
            page=page,
            per_page=per_page,
            error_out=False
        )

    @classmethod
    def get_visible_sites(cls, limit: int = None):
        """✅ Obtiene sitios visibles - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.is_visible == True).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_province(cls, province: str):
        """✅ Obtiene sitios por provincia - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.province.ilike(f'%{province.strip()}%')).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_city(cls, city: str):
        """✅ Obtiene sitios por ciudad - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.city.ilike(f'%{city.strip()}%')).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_conservation_status(cls, status: ConservationStatus):
        """✅ Obtiene sitios por estado de conservación - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.conservation_status == status).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_in_area(cls, min_lat: float, max_lat: float, min_lng: float, max_lng: float):
        """✅ Obtiene sitios en un área geográfica específica - SQLAlchemy 2.0+"""
        stmt = select(cls).where(
            and_(
                cls.latitude >= min_lat,
                cls.latitude <= max_lat,
                cls.longitude >= min_lng,
                cls.longitude <= max_lng
            )
        ).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_recent_sites(cls, days: int = 30, is_visible: bool = True):
        """✅ Obtiene sitios creados recientemente - SQLAlchemy 2.0+"""
        from datetime import timedelta
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

        conditions = [cls.created_at >= cutoff_date]
        if is_visible is not None:
            conditions.append(cls.is_visible == is_visible)

        stmt = select(cls).where(and_(*conditions)).order_by(cls.created_at.desc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def count_by_status(cls):
        """✅ Cuenta sitios por estado de conservación - SQLAlchemy 2.0+"""
        result = {}
        for status in ConservationStatus:
            stmt = select(db.func.count(cls.id)).where(cls.conservation_status == status)
            count = db.session.execute(stmt).scalar()
            result[status.value] = count
        return result

    @classmethod
    def count_by_visibility(cls):
        """✅ Cuenta sitios por visibilidad - SQLAlchemy 2.0+"""
        visible_stmt = select(db.func.count(cls.id)).where(cls.is_visible == True)
        hidden_stmt = select(db.func.count(cls.id)).where(cls.is_visible == False)

        visible_count = db.session.execute(visible_stmt).scalar()
        hidden_count = db.session.execute(hidden_stmt).scalar()

        return {
            'visible': visible_count,
            'hidden': hidden_count,
            'total': visible_count + hidden_count
        }

    def to_dict(self, include_relations: bool = False) -> dict:
        """Convierte el sitio a diccionario"""
        data = {
            'id': self.id,
            'name': self.name,
            'brief_description': self.brief_description,
            'full_description': self.full_description,
            'city': self.city,
            'province': self.province,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'conservation_status': self.conservation_status.value,
            'inauguration_year': self.inauguration_year,
            'category': self.category.value,
            'is_visible': self.is_visible,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_relations:
            data['tags'] = [tag.name for tag in self.tags]
            data['created_by'] = self.created_by.get_full_name() if self.created_by else None
            data['last_modified_by'] = self.last_modified_by.get_full_name() if self.last_modified_by else None

        return data

    def __repr__(self) -> str:
        return f'<HistoricSite {self.name}>'


class SiteHistory(Base):  # ✅ Cambiar de db.Model a Base
    """
    Modelo para el historial de modificaciones de sitios
    """
    __tablename__ = 'site_history'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_id: Mapped[int] = mapped_column(Integer, ForeignKey('historic_sites.id'), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    action_type: Mapped[ActionType] = mapped_column(Enum(ActionType), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    site: Mapped["HistoricSite"] = relationship("HistoricSite", back_populates="history")
    user: Mapped["User"] = relationship("User", back_populates="site_modifications")

    @classmethod
    def get_site_history(cls, site_id: int, limit: int = None):
        """✅ Obtiene el historial de un sitio específico - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.site_id == site_id).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_user_modifications(cls, user_id: int, limit: int = None):
        """✅ Obtiene las modificaciones de un usuario específico - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.user_id == user_id).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_recent_activity(cls, days: int = 7):
        """✅ Obtiene actividad reciente del sistema - SQLAlchemy 2.0+"""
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
            'action_type': self.action_type.value,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }

    def __repr__(self) -> str:
        return f'<SiteHistory {self.action_type.value} by {self.user.email}>'