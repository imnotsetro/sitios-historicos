from flask import Blueprint, render_template, request, redirect, url_for, flash, session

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
            form.email.errors.append("El usuario esta bloqueado.")
            return render_template("login.html", form=form)

        maintenance_mode = feature_flag.FeatureFlag.get_flag_by_name('admin_maintenance_mode')

        if maintenance_mode and maintenance_mode.is_enabled and not usuario.is_system_admin:
            flash("El sistema esta en mantenimiento.", "warning")
            return redirect("/")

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
