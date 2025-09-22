from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, AnyOf


class UserCreateForm(FlaskForm):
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

    password = PasswordField('Contraseña',
                             validators=[DataRequired("Este campo es obligatorio"), Length(min=8, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                             description='Ingresa la contraseña (mínimo 8 caracteres)')

    confirm_password = PasswordField('Confirmar Contraseña',
                             validators=[DataRequired(), EqualTo('password', message='Las contraseñas deben coincidir')],
                                     description='Repita la contraseña')