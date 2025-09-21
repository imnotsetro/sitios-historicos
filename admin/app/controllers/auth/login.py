from flask import Blueprint, render_template, request, redirect, url_for, flash, session

# Definimos el blueprint con nombre de controlador
login = Blueprint("loginController", __name__, url_prefix="/auth")

# Ruta para login
@login.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # 🔹 Aquí deberías reemplazar por validación real contra la base de datos
        if email == "admin@test.com" and password == "1234":
            session["user"] = email
            flash("Inicio de sesión exitoso", "success")
            return redirect(url_for("home"))  # Ajusta al endpoint real de tu home
        else:
            flash("Usuario o contraseña incorrectos", "error")

    return render_template("login.html")


# Ruta para logout
@login.route("/logout")
def logout():
    session.pop("user", None)
    flash("Sesión cerrada correctamente", "success")
    return redirect(url_for("loginController.login"))
