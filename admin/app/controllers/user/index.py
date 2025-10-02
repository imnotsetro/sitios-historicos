# app/controllers/user/index.py
from flask import Blueprint, render_template, request
from sqlalchemy import select, and_
from app.database.database import db
from app.database.models.user import User
from app.database.models.role import Role

user_index_blueprint = Blueprint("user_index", __name__, url_prefix="/user")

@user_index_blueprint.get("/")
def index():
    # Query params
    q             = (request.args.get("q") or "").strip()
    role_id_raw   = (request.args.get("role_id") or "").strip()
    is_active_raw = (request.args.get("is_active") or "").strip()  # "", "true", "false"
    page          = int(request.args.get("page", 1))
    per_page      = int(request.args.get("per_page", 25))
    order_dir     = (request.args.get("dir") or "desc").lower()    # "asc" | "desc"

    # Normalización de flags
    is_active = None
    if is_active_raw == "true":
        is_active = True
    elif is_active_raw == "false":
        is_active = False

    role_id_int = int(role_id_raw) if role_id_raw.isdigit() else None

    pagination = User.search_users(
        email=q or None,
        role_id=role_id_int or None,
        is_active=is_active,
        page=page,
        per_page=per_page,
        order_by="created_at",
        order_direction=("asc" if order_dir == "asc" else "desc"),
        exclude_system_admin=True,
    )
    users = pagination.items

    roles = Role.all()

    # Nombre del rol seleccionado
    selected_role_name = None
    if role_id_int is not None:
        role = Role.find(role_id_int)
        selected_role_name = role.name if role else None

    return render_template(
        "user/index.html",
        users=users,
        pagination=pagination,
        q=q,
        role_id=role_id_raw,          # como string para el binding del <select>
        is_active_raw=is_active_raw,
        selected_role_name=selected_role_name,
        roles=roles,
        order_dir=order_dir,
    )