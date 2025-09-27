# app/controllers/user/index.py
from flask import Blueprint, render_template, request
from sqlalchemy import select, and_
from app.database.database import db
from app.database.models.user import User
from app.database.models.role import Role

user_index_blueprint = Blueprint("user_index", __name__, url_prefix="/user")

@user_index_blueprint.get("/")
def index():
    # Parámetros
    q             = (request.args.get("q") or "").strip()
    role_name     = (request.args.get("role_name") or "").strip()
    is_active_raw = (request.args.get("is_active") or "").strip()  # "", "true", "false"
    page          = int(request.args.get("page", 1))
    per_page      = int(request.args.get("per_page", 25))

    # Condiciones base: NUNCA listar system_admin
    conditions = [User.is_system_admin.is_(False)]

    if q:
        conditions.append(User.email.ilike(f"%{q}%"))
    if role_name:
        conditions.append(Role.name == role_name)

    # El UI manda is_active; filtramos tal cual
    if is_active_raw == "true":
        conditions.append(User.is_active.is_(True))
    elif is_active_raw == "false":
        conditions.append(User.is_active.is_(False))

    stmt = (
        select(User)
        .join(Role)                         # relación User.role_id -> Role.id
        .where(and_(*conditions))
        .order_by(User.email.asc())
    )

    pagination = db.paginate(stmt, page=page, per_page=min(per_page, 25), error_out=False)
    users = pagination.items

    # Roles para el dropdown
    roles = db.session.execute(select(Role).order_by(Role.name.asc())).scalars().all()

    return render_template(
        "user/index.html",
        users=users,
        pagination=pagination,
        q=q,
        role_name=role_name,
        is_active_raw=is_active_raw,
        roles=roles,
    )