from flask_wtf import FlaskForm
from wtforms import PasswordField
from wtforms import EmailField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    email = EmailField('Email',
                        validators=[DataRequired("Este campo es obligatorio"), Email("El campo debe ser un correo electrónico")],
                        description='ejemplo@correo.com')

    password = PasswordField('Contraseña',
                             validators=[DataRequired("Este campo es obligatorio")],
                             description='Contraseña')