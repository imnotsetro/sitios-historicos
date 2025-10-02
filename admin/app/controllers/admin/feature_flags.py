from flask import Blueprint, render_template, redirect, url_for, abort, session, flash, request
from app.database.database import db
from app.database.models import FeatureFlag as FeatureFlagModel, User as UserModel, User

feature_flags_blueprint = Blueprint("feature_flags", __name__, url_prefix="/admin")

# ---- constantes de validación ----
MAINTENANCE_FLAGS = {"admin_maintenance_mode", "portal_maintenance_mode"}
MAX_MAINT_MSG_LEN = 255
# ----------------------------------------

def _require_system_admin():
    # Rebotar si no tiene una sesion activa
    if 'user_id' not in session:
        return redirect(url_for('home'))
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

    will_enable = not flag.is_enabled

    maintenance_message = None
    if will_enable and flag.name in MAINTENANCE_FLAGS:
        maintenance_message = (request.form.get('maintenance_message') or '').strip()
        if not maintenance_message:
            flash('Debes ingresar un mensaje de mantenimiento para activar este modo.', 'danger')
            return redirect(url_for('feature_flags.list_feature_flags'))
        if len(maintenance_message) > MAX_MAINT_MSG_LEN:
            flash(f'El mensaje no puede superar {MAX_MAINT_MSG_LEN} caracteres.', 'danger')
            return redirect(url_for('feature_flags.list_feature_flags'))

    flag.toggle(current_user, maintenance_message=maintenance_message)
    db.session.commit()

    flash(f'Flag "{flag.title}" actualizado a {"ON" if flag.is_enabled else "OFF"}', 'success')
    return redirect(url_for('feature_flags.list_feature_flags'))