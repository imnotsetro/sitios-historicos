from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, Optional


class UserUpdateForm(FlaskForm):
    email = EmailField('Email',
                        validators=[DataRequired("Este campo es obligatorio"), Email("El campo debe ser un correo electrónico"), Length(max=100, message="No debe exceder %(max)d caracteres")],
                        description='ejemplo@correo.com')

    first_name = StringField('Nombre',
                           validators=[DataRequired("Este campo es obligatorio"), Length(min=3, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                           description='Juan')

    last_name = StringField('Apellido',
                           validators=[DataRequired("Este campo es obligatorio"), Length(min=3, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                           description='Gomez')

    role_id = SelectField('Rol',
                           choices=[], coerce=int,
                           validators=[DataRequired("Debe seleccionar un rol")])

    password = PasswordField('Nueva Contraseña (opcional)',
                             validators=[Optional(), Length(min=8, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                             description='Dejar vacío para mantener la contraseña actual')

    confirm_password = PasswordField('Confirmar Nueva Contraseña',
                             validators=[Optional(), EqualTo('password', message='Las contraseñas deben coincidir')],
                             description='Confirmar nueva contraseña si se cambió')