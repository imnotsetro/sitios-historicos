from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from sqlalchemy.exc import IntegrityError

from app.database.database import db
from app.database.models.user import User
from app.database.models.role import Role
from app.forms.user.create import CreateForm

user_create_blueprint = Blueprint("user", __name__, url_prefix="/user")


def _get_role_choices():
    roles = Role.all()
    return [(r.id, r.name) for r in roles]

@user_create_blueprint.route('/create', methods=['GET'])
def create_get():
    form = CreateForm()
    form.role_id.choices = _get_role_choices()
    if not form.role_id.choices:
        current_app.logger.warning("No hay roles cargados en la tabla 'roles'.")
        flash("No hay roles configurados. Contacte al administrador.", "warning")
    return render_template('create_user_form.html', form=form)

@user_create_blueprint.route('/create', methods=['POST'])
def create_post():
    form = CreateForm()
    form.role_id.choices = _get_role_choices()

    # validar CSRF+campos
    if not form.validate_on_submit():
        current_app.logger.debug("Form validation failed. errors=%s", form.errors)
        return render_template('create_user_form.html', form=form), 400

    # extracción / normalización
    email = form.email.data.strip().lower()
    first_name = form.first_name.data.strip()
    last_name = form.last_name.data.strip()
    password = form.password.data
    role_id = form.role_id.data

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
    except IntegrityError as ie:
        db.session.rollback()
        current_app.logger.exception("IntegrityError al crear usuario: %s", getattr(ie, "orig", ie))
        err = str(getattr(ie, "orig", ie)).lower()
        if "unique" in err and "email" in err:
            flash("El email ingresado ya pertenece a otro usuario.", "danger")
        elif "foreign key" in err or "foreignkey" in err:
            flash("Rol inválido.", "danger")
        else:
            flash("No fue posible crear el usuario. Error interno.", "danger")
        return redirect(url_for('user.create_get'))
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception("Error inesperado creando usuario: %s", e)
        flash("Ocurrió un error interno al crear el usuario.", "danger")
        return redirect(url_for('user.create_get'))

    flash("Usuario creado correctamente.", "success")
    return redirect(url_for('user.create_get'))