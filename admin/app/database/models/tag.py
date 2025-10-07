from datetime import datetime, timezone
from sys import exception

from flask import flash
from setuptools import errors
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, select, and_
import re
import unicodedata

from app.database.database import db, Base  # ✅ Cambiar de ..db a ..database y agregar Base
from app.database.models.associations import site_tags
from app.forms.tag.update import TagUpdateForm


class TagNameNotAvailableError(Exception):
    """Se lanza cuando el nombre del Tag ya existe o no está disponible."""
    pass

class TagNameUnmodifiedError(Exception):
    """Se lanza cuando el nombre del Tag no sufre modificaciones."""
    pass

class Tag(Base):  # ✅ Cambiar de db.Model a Base
    """
    Modelo de Etiquetas para sitios históricos
    """
    __tablename__ = 'tags'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relaciones
    sites: Mapped[list["HistoricSite"]] = relationship(
        "HistoricSite",
        secondary=site_tags,
        back_populates="tags"
    )

    def __init__(self, name: str):
        self.name = name.strip()
        self.slug = self.generate_slug(self.name)

    @staticmethod
    def generate_slug(name: str) -> str:
        """Genera un slug a partir del nombre"""
        # Normalizar caracteres unicode
        slug = unicodedata.normalize('NFD', name.lower())
        # Remover acentos
        slug = ''.join(c for c in slug if unicodedata.category(c) != 'Mn')
        # Reemplazar espacios y caracteres especiales con guiones
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')

    @classmethod
    def create(cls, name: str):
        new_tag = Tag(name=name)
        db.session.add(new_tag)
        db.session.commit()
        return new_tag

    @classmethod
    def get_or_create(cls, name: str):
        """✅ Obtiene un tag existente o lo crea si no existe - SQLAlchemy 2.0+"""
        slug = cls.generate_slug(name)

        # ✅ Nueva sintaxis para SQLAlchemy 2.0+
        stmt = select(cls).where(cls.slug == slug)
        tag = db.session.execute(stmt).scalar_one_or_none()

        if not tag:
            tag = cls(name=name)
            db.session.add(tag)
        return tag

    def can_be_deleted(self) -> bool:
        """Verifica si el tag puede ser eliminado (no tiene sitios asociados)"""
        return len(self.sites) == 0

    @classmethod
    def search_tags(cls, name: str = None, page: int = 1, per_page: int = 25,
                    order_by: str = 'name', order_direction: str = 'asc'):
        """✅ Búsqueda de tags con paginación - SQLAlchemy 2.0+ y Flask-SQLAlchemy 3+"""

        # Construir la query base
        stmt = select(cls)

        # Lista de condiciones
        conditions = []

        # Aplicar filtros
        if name:
            conditions.append(cls.name.ilike(f'%{name.strip()}%'))

        # Aplicar condiciones si las hay
        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Aplicar ordenamiento
        order_column = getattr(cls, order_by, cls.name)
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
    def get_all_tags(cls, order_by: str = 'name'):
        """✅ Obtiene todos los tags ordenados - SQLAlchemy 2.0+"""
        order_column = getattr(cls, order_by, cls.name)
        stmt = select(cls).order_by(order_column.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_popular_tags(cls, limit: int = 10):
        """✅ Obtiene los tags más populares por número de sitios - SQLAlchemy 2.0+"""
        # Esta query es más compleja, pero aquí tienes un ejemplo básico
        stmt = (
            select(cls)
            .join(site_tags)
            .group_by(cls.id)
            .order_by(db.func.count(site_tags.c.site_id).desc())
            .limit(limit)
        )
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def find_by_slug(cls, slug: str):
        """✅ Busca un tag por su slug - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.slug == slug)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find_by_name(cls, name: str):
        """✅ Busca un tag por su nombre exacto - SQLAlchemy 2.0+"""
        stmt = select(cls).where(cls.name == name.strip())
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def find(cls, tag_id: int):
        stmt = select(cls).where(cls.id == tag_id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def name_available (cls, name: str):
        """ Chequea que el nombre solo haya sido usado en el tag a modificar """
        """ UTIL PARA MODIFICAR NOMBRE DE TAGS """
        """ Retornaria un unico tag que seria el que se quiere modificar """
        return cls.find_by_name(name) is None

    @classmethod
    def slug_available (cls, slug: str):
        """ Retorna true si solo fue usado en el tag que se quiere modificar """
        return cls.find_by_slug(slug) is None


    @classmethod
    def update(cls, form:TagUpdateForm):
        tag = cls.find(form.id.data)
        form.name.errors = []
        form.slug.errors = []

        candidate_name = form.name.data
        if Tag.name_available(candidate_name):
            tag.name = candidate_name

        elif candidate_name == tag.name:
            form.name.errors.append('Nombre de tag no modificado.')
            raise TagNameUnmodifiedError(f"El nombre '{candidate_name}' no ha sido modificado")

        else:
            form.name.errors.append('Nombre de tag no disponible.')
            if errors:
                raise TagNameNotAvailableError(f"El nombre '{candidate_name}' no está disponible")

        candidate_slug = Tag.generate_slug(candidate_name)
        while not Tag.slug_available(candidate_slug):
            candidate_slug += '-'
        tag.slug = candidate_slug

        db.session.add(tag)
        db.session.commit()

    @classmethod
    def __delete__(cls, tag_id):
        tag = cls.find(tag_id)
        if tag.can_be_deleted():
            db.session.delete(tag)
            db.session.commit()
        else:
            raise Exception(f"El tag '{tag.name}' no puede ser eliminado porque tiene sitios asociados.")

    def to_dict(self) -> dict:
        """Convierte el tag a diccionario"""
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'created_at': self.created_at.isoformat(),
            'sites_count': len(self.sites)
        }

    def __repr__(self) -> str:
        return f'<Tag {self.name}>'