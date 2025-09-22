from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from sqlalchemy.exc import IntegrityError

from admin.app.database.database import db
from admin.app.database.models.user import User
from admin.app.database.models.role import Role
from admin.app.forms.user.create import UserCreateForm

user_create_blueprint = Blueprint("user", __name__, url_prefix="/user")


def _get_role_choices():
    roles = Role.all()
    return [(r.id, r.name) for r in roles]

#JUNTAR GET Y POST
# LOGGER FUERA
@user_create_blueprint.route('/create', methods=['GET', 'POST'])
def create_post():
    form = UserCreateForm()
    form.role_id.choices = _get_role_choices()

    if not form.role_id.choices:
        flash("No hay roles disponibles. Contacta al administrador.", "warning")

    # validar CSRF+campos
    if form.validate_on_submit():

        # extracción / normalización
        email = form.email.data.strip().lower()
        first_name = form.first_name.data.strip()
        last_name = form.last_name.data.strip()
        password = form.password.data
        role_id = form.role_id.data

        if User.find_by_email(email):
            form.email.errors.append("El email ya está registrado.")
            return render_template('user/create_user_form.html', form=form), 400

        if not Role.find(role_id):
            form.role_id.errors.append("Rol inválido.")
            return render_template('user/create_user_form.html', form=form), 400

        # crear usuario y manejo de errores
        try:
            User.create(
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                role_id=int(role_id),
                is_active=True,
                is_system_admin=False
            )

        except Exception as e:
            db.session.rollback()
            flash("No fue posible crear el usuario. Error interno.", "danger")
            return render_template('user/create_user_form.html', form=form), 400

        flash("Usuario creado correctamente.", "success")

        form = UserCreateForm(formdata=None)
        form.role_id.choices = _get_role_choices()
        return render_template('user/create_user_form.html', form=form)

    return render_template('user/create_user_form.html', form=form)