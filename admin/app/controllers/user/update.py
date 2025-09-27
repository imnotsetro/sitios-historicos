from flask import Blueprint, render_template, flash, redirect, url_for, request

from app.database.database import db
from app.database.models.user import User
from app.database.models.role import Role
from app.forms.user.update import UserUpdateForm

user_update_blueprint = Blueprint("user_update", __name__, url_prefix="/user")


def _get_role_choices():
    roles = Role.all()
    return [(r.id, r.name) for r in roles]


@user_update_blueprint.route('/update/<int:user_id>', methods=['GET', 'POST'])
def update(user_id):
    user = User.find_by_id(user_id)

    if not user:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for('user_index.index'))

    form = UserUpdateForm()
    form.role_id.choices = _get_role_choices()

    if not form.role_id.choices:
        flash("No hay roles disponibles. Contacta al administrador.", "warning")

    # Si es GET, pre-llenar el formulario con los datos actuales
    if request.method == 'GET':
        form.email.data = user.email
        form.first_name.data = user.first_name
        form.last_name.data = user.last_name
        form.role_id.data = user.role_id

    # Validar CSRF+campos
    if form.validate_on_submit():
        # Extracción / normalización
        email = form.email.data.strip().lower()
        first_name = form.first_name.data.strip()
        last_name = form.last_name.data.strip()
        password = form.password.data
        role_id = form.role_id.data

        # Verificar si el email ya existe en otro usuario
        existing_user = User.find_by_email(email)
        if existing_user and existing_user.id != user.id:
            form.email.errors.append("El email ya está registrado por otro usuario.")
            return render_template('user/update.html', form=form, user=user), 400

        # Actualizar usuario
        try:
            # Actualizar campos básicos
            user.email = User.validate_and_normalize_email(email)
            user.first_name = first_name.strip().lower().capitalize()
            user.last_name = last_name.strip().lower().capitalize()
            user.role_id = int(role_id)

            # Solo actualizar la contraseña si se proporcionó una nueva
            if password and password.strip():
                user.set_password(password)

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            flash("No fue posible actualizar el usuario. Error interno.", "danger")
            return render_template('user/update.html', form=form, user=user), 400

        flash("Usuario actualizado correctamente.", "success")
        return redirect(url_for('user_index.index'))

    return render_template('user/update.html', form=form, user=user)