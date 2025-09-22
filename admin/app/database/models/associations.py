from sqlalchemy import Table, Column, Integer, ForeignKey
from admin.app.database.database import Base

# Tabla de asociación para sitios y tags (muchos a muchos)
site_tags = Table(
    'site_tags',
    Base.metadata,
    Column('site_id', Integer, ForeignKey('historic_sites.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True)
)

# Tabla de asociación para roles y permisos (muchos a muchos)
role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True)
)