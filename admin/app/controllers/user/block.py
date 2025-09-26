from urllib.parse import urlparse

from flask import Blueprint, request, redirect, url_for, flash
from app.database.database import db
from app.database.models.user import User

user_block_blueprint = Blueprint("user_block", __name__, url_prefix="/users")


def _fallback_next():
    # Si no vino "next" válido, volvemos al índice de usuarios
    return url_for("user_index.index")


def _safe_next(next_url: str | None) -> str:
    """Evita open redirects: solo permite rutas locales"""
    if not next_url:
        return _fallback_next()
    parsed = urlparse(next_url)
    return next_url if not parsed.netloc else _fallback_next()


@user_block_blueprint.post("/<int:user_id>/block")
def block(user_id: int):
    user = User.find_by_id(user_id)
    next_url = _safe_next(request.form.get("next"))

    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(next_url)

    if not user.can_be_blocked():
        flash("Este usuario no puede ser bloqueado (Administrador/System Admin).", "error")
        return redirect(next_url)

    if user.is_active is False:
        flash(f"El usuario {user.email} ya estaba bloqueado.", "info")
        return redirect(next_url)

    user.block()
    db.session.commit()
    flash(f"Usuario {user.email} bloqueado correctamente.", "success")
    return redirect(next_url)


@user_block_blueprint.post("/<int:user_id>/unblock")
def unblock(user_id: int):
    user = User.find_by_id(user_id)
    next_url = _safe_next(request.form.get("next"))

    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(next_url)

    if user.is_active:
        flash(f"El usuario {user.email} ya esta activo.", "info")
        return redirect(next_url)

    user.is_active = True
    db.session.commit()
    flash(f"Usuario {user.email} desbloqueado correctamente.", "success")
    return redirect(next_url)