from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, AnyOf


class RegisterForm(FlaskForm):
    email = EmailField('Email',
                        validators=[DataRequired("Este campo es obligatorio"), Email("El campo debe ser un correo electrónico"), Length(max=100, message="No debe exceder %(max)d caracteres")],
                        description='ejemplo@correo.com')

    first_name = StringField('Nombre',
                           validators=[DataRequired("Este campo es obligatorio"), Length(min=3, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                           description='Ingresa tu nombre')

    last_name = StringField('Apellido',
                           validators=[DataRequired("Este campo es obligatorio"), Length(min=3, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                           description='Ingresa tu apellido')

    role = SelectField('Rol',
        choices=[(4, 'Usuario Publico'), (3, 'Editor'), (2, 'Admin')],
        coerce=int,
        validators=[DataRequired("Debe seleccionar un rol"), AnyOf([2,3,4], message="Rol inválido")]
    )

    password = PasswordField('Contraseña',
                             validators=[DataRequired("Este campo es obligatorio"), Length(min=8, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                             description='Ingresa tu contraseña (mínimo 8 caracteres)')

    confirm_password = PasswordField('Confirmar Contraseña',
                             validators=[DataRequired(), EqualTo('password', message='Las contraseñas deben coincidir')],
                                     description='Repite la contraseña')