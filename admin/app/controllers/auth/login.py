from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort

from app.database.models import feature_flag
from app.database.models.user import User
from app.forms.auth.login import LoginForm

login_bp = Blueprint("loginController", __name__, url_prefix="/auth")

# Ruta para login
@login_bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = User.find_by_email(email)
        correcto = usuario.check_password(form.password.data) if usuario else False

        if not correcto:
            form.email.errors.append("Credenciales incorrectas.")
            return render_template("login.html", form=form)

        if not usuario.is_active:
            abort(403,"Tu cuenta se encuentra temporalmente bloqueada. Por favor, contactá al administrador para resolver el problema.")

        maintenance_mode = feature_flag.FeatureFlag.get_flag_by_name('admin_maintenance_mode')

        mantenimiento = maintenance_mode and maintenance_mode.is_enabled
        if mantenimiento and not usuario.is_system_admin:
            abort(503,"Modo mantenimiento activado. Las funciones habituales están inhabilitadas. Sepa disculpar las molestias.")
        elif mantenimiento and usuario.is_system_admin:
            return redirect(url_for("feature_flags.list_feature_flags"))

        session["user_id"] = usuario.id
        session['first_name'] = usuario.first_name
        session['last_name'] = usuario.last_name
        session['email'] = usuario.email

        return redirect("/")

    return render_template("login.html", form=form)


# Ruta para logout
@login_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("loginController.login"))
