from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey, UniqueConstraint, select, func

from app.database.database import db, Base


class Favorite(Base):
    """
    Modelo de Favoritos - Relación muchos a muchos entre PublicUser y HistoricSite
    """
    __tablename__ = 'favorites'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    public_user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('public_users.id'),
        nullable=False,
        index=True
    )
    historic_site_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('historic_sites.id'),
        nullable=False,
        index=True
    )

    # Relaciones
    public_user: Mapped["PublicUser"] = relationship(
        "PublicUser",
        back_populates="favorites"
    )

    historic_site: Mapped["HistoricSite"] = relationship(
        "HistoricSite",
        back_populates="favorited_by"
    )

    # Constraint para evitar duplicados
    __table_args__ = (
        UniqueConstraint('public_user_id', 'historic_site_id', name='uq_user_site_favorite'),
    )

    @classmethod
    def add_favorite(cls, public_user_id: int, historic_site_id: int):
        """Agrega un sitio a favoritos del usuario"""
        existing = cls.find_favorite(public_user_id, historic_site_id)
        if existing:
            return existing

        favorite = cls(public_user_id=public_user_id, historic_site_id=historic_site_id)
        db.session.add(favorite)
        db.session.commit()
        return favorite

    @classmethod
    def remove_favorite(cls, public_user_id: int, historic_site_id: int):
        """Remueve un sitio de favoritos del usuario"""
        favorite = cls.find_favorite(public_user_id, historic_site_id)
        if favorite:
            db.session.delete(favorite)
            db.session.commit()
            return True
        return False

    @classmethod
    def find_favorite(cls, public_user_id: int, historic_site_id: int):
        """Busca un favorito específico"""
        stmt = select(cls).where(
            cls.public_user_id == public_user_id,
            cls.historic_site_id == historic_site_id
        )
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def get_user_favorites(cls, public_user_id: int, page: int = 1, per_page: int = 25):
        """Obtiene todos los favoritos de un usuario paginados"""
        stmt = select(cls).where(cls.public_user_id == public_user_id)

        # Contar total
        total_stmt = select(func.count(cls.id)).where(cls.public_user_id == public_user_id)
        total = db.session.execute(total_stmt).scalar() or 0

        # Paginar
        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        favorites = db.session.execute(stmt).scalars().all()

        total_pages = max(1, (total + per_page - 1) // per_page)

        return {
            'data': favorites,
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }

    @classmethod
    def get_site_favorites(cls, historic_site_id: int, page: int = 1, per_page: int = 25):
        """Obtiene todos los usuarios que tienen un sitio como favorito (paginado)"""
        stmt = select(cls).where(cls.historic_site_id == historic_site_id)

        # Contar total
        total_stmt = select(func.count(cls.id)).where(cls.historic_site_id == historic_site_id)
        total = db.session.execute(total_stmt).scalar() or 0

        # Paginar
        offset = (page - 1) * per_page
        stmt = stmt.limit(per_page).offset(offset)

        favorites = db.session.execute(stmt).scalars().all()

        total_pages = max(1, (total + per_page - 1) // per_page)

        return {
            'data': favorites,
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }

    @classmethod
    def count_user_favorites(cls, public_user_id: int) -> int:
        """Cuenta los favoritos de un usuario"""
        stmt = select(func.count(cls.id)).where(cls.public_user_id == public_user_id)
        return db.session.execute(stmt).scalar() or 0

    @classmethod
    def count_site_favorites(cls, historic_site_id: int) -> int:
        """Cuenta cuántos usuarios tienen un sitio como favorito"""
        stmt = select(func.count(cls.id)).where(cls.historic_site_id == historic_site_id)
        return db.session.execute(stmt).scalar() or 0

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'public_user_id': self.public_user_id,
            'historic_site_id': self.historic_site_id
        }

    def __repr__(self) -> str:
        return f'<Favorite user_id={self.public_user_id} site_id={self.historic_site_id}>'