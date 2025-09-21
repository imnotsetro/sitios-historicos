from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from  admin.app.database.models.user import User

login_bp = Blueprint("loginController", __name__, url_prefix="/auth")

# Ruta para login
@login_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        usuario = User.find_by_email(email)
        if usuario is not None and usuario.check_password(password):
            session["user"] = email
            flash("Inicio de sesión exitoso", "success")
            return redirect(url_for("home"))  # Ajusta al endpoint real de tu home
        else:
            flash("Usuario o contraseña incorrectos", "error")

    return render_template("login.html")


# Ruta para logout
@login_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("Sesión cerrada correctamente", "success")
    return redirect("login.html")
