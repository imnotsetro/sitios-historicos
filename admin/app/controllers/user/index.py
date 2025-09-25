from math import ceil

from flask import Blueprint, render_template, request
from sqlalchemy import select

from app.database.database import db
from app.database.models.user import User
from app.database.models.role import Role

user_index_blueprint = Blueprint("user_index", __name__, url_prefix="/user")


@user_index_blueprint.get('/')
def index():
    # Parámetros de paginación
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 25))

    # Parámetros de filtros
    email_q = (request.args.get('q') or "").strip()  # búsqueda por email
    role_name = (request.args.get('role_name') or "").strip() or None
    is_active_raw = request.args.get('is_active', '').strip()  # expected '', 'true', 'false'

    # Procesar el filtro is_active correctamente
    is_active = None
    if is_active_raw.lower() == 'true':
        is_active = True
    elif is_active_raw.lower() == 'false':
        is_active = False
    # Si is_active_raw está vacío o es cualquier otro valor, is_active queda como None

    # Usar el métod del modelo para obtener resultados paginados con todos los filtros
    pagination = User.search_users(
        email=email_q if email_q else None,  # Solo pasar email si no está vacío
        is_active=is_active,  # Puede ser True, False o None
        role_name=role_name,  # Ya es None si está vacío
        page=page,
        per_page=per_page,
    )

    users = pagination.items

    # Calcular total de páginas
    total_pages = ceil(pagination.total / pagination.per_page) if pagination.per_page else 1

    # Cargar todos los roles para el dropdown de filtros
    roles_stmt = select(Role).order_by(Role.name.asc())
    roles = db.session.execute(roles_stmt).scalars().all()

    return render_template(
        'user/index_user.html',
        users=users,
        pagination=pagination,
        total_pages=total_pages,
        q=email_q,  # Pasar el valor de búsqueda por email
        role_name=role_name or '',  # Pasar el rol seleccionado
        is_active=is_active,  # Pasar el estado activo seleccionado (True, False o None)
        is_active_raw=is_active_raw,  # Pasar el valor raw para el template
        roles=roles,
    )