from flask import Blueprint, render_template, request, url_for
from sqlalchemy import select, or_
from sqlalchemy.orm import joinedload

from app.database.database import db
from app.database.models.user import User

user_index_blueprint = Blueprint("user_index", __name__, url_prefix="/user")


@user_index_blueprint.get('/')
def index():
    # parámetros
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    q = request.args.get('q', '').strip()  # búsqueda simple (email / nombre / apellido)

    # construimos la consulta base: traer usuarios que NO sean system admins
    stmt = select(User).options(joinedload(User.role)).where(User.is_system_admin == False)

    # aplicar búsqueda simple (si existe)
    if q:
        like_q = f"%{q}%"
        stmt = stmt.where(
            or_(
                User.email.ilike(like_q),
                User.first_name.ilike(like_q),
                User.last_name.ilike(like_q),
            )
        )

    # orden por creación descendente (podés cambiar)
    stmt = stmt.order_by(User.created_at.desc())

    # paginación eficiente con SQLAlchemy + Flask-SQLAlchemy
    pagination = db.paginate(stmt, page=page, per_page=per_page, error_out=False)

    # items (lista de User)
    users = pagination.items
    total_pages = min((pagination.total // pagination.per_page) + 1, 100)

    return render_template(
        'user/index_user.html',
        users=users,
        pagination=pagination,
        q=q,
        per_page=per_page,
        total_pages = total_pages
    )