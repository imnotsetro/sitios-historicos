from flask import Blueprint, render_template, redirect, url_for, abort, session, flash
from app.database.database import db
from app.database.models import FeatureFlag as FeatureFlagModel, User as UserModel, User

# Mantengo el nombre/registro del blueprint para no tocar create_app
feature_flags_blueprint = Blueprint("feature_flags", __name__, url_prefix="/admin")

def _require_system_admin():
    # Solo System Admin puede ver/modificar Feature Flags
    current_user = User.find_by_id(session['user_id'])
    is_admin = bool(current_user and current_user.is_system_admin)

    if not is_admin:
        return redirect(url_for('home'))

@feature_flags_blueprint.get('/feature_flags')
def list_feature_flags():
    resp = _require_system_admin()
    if resp:
        return resp

    flags = FeatureFlagModel.get_all_flags()
    return render_template('admin/feature_flags.html', flags=flags)

@feature_flags_blueprint.post('/feature_flags/<int:flag_id>/toggle')
def toggle_feature_flag(flag_id: int):
    resp = _require_system_admin()
    if resp:
        return resp

    flag = FeatureFlagModel.find(flag_id)
    if not flag:
        abort(404)

    current_user = UserModel.find_by_id(session['user_id'])
    flag.toggle(current_user)   # registra usuario y fecha
    db.session.commit()

    flash(f'Flag "{flag.title}" actualizado a {"ON" if flag.is_enabled else "OFF"}', 'success')
    return redirect(url_for('feature_flags.list_feature_flags'))