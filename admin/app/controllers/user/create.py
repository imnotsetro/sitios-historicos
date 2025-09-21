from flask import Blueprint, render_template, flash, redirect, url_for
from app.forms.user.register import RegisterForm

user_create_blueprint = Blueprint("user", __name__, url_prefix="/user")

# Simulación de "BD en memoria"
#DEBE BORRARSE AL IMPLEMENTAR BD
users = [
    {"email": "test@example.com"},
    {"email": "user@correo.com"}
]

@user_create_blueprint.route('/create', methods=['GET'])
def create_get():
    form = RegisterForm()
    return render_template('create_user_form.html', form=form)

@user_create_blueprint.route('/create', methods=['POST'])
def create_post():
    form = RegisterForm()
    if not form.validate():
        return render_template('create_user_form.html', form=form), 400

    email = form.email.data.strip().lower()

    # Validar si ya existe
    if any(u["email"] == email for u in users):
        flash('Un usuario ya fue creado con ese email.', 'danger')
        return redirect(url_for('user.create_get'))

    # Simular guardado
    users.append({"email": email})
    flash('Usuario creado correctamente.', 'success')
    return redirect(url_for('user.create_get'))