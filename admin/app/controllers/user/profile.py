from flask import Blueprint, render_template, redirect, url_for, flash, session
from app.database.models.user import User

user_profile_blueprint = Blueprint("user_profile", __name__, url_prefix="/user")


@user_profile_blueprint.get('/profile')
def profile():
    """
    Muestra el perfil del usuario autenticado actualmente
    Solo permite ver el propio perfil, no el de otros usuarios
    """
    # Verificar si el usuario está autenticado
    if 'user_id' not in session:
        flash("Debe iniciar sesión para ver su perfil.", "warning")
        return redirect(url_for('loginController.login'))

    # Obtener el usuario autenticado
    user = User.find_by_id(session['user_id'])

    if not user:
        flash("Usuario no encontrado. Por favor, inicie sesión nuevamente.", "danger")
        # Limpiar la sesión si el usuario no existe
        session.clear()
        return redirect(url_for('loginController.login'))

    return render_template('user/profile.html', user=user)