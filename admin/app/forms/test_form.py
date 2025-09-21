# forms.py
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, IntegerField, SelectField, RadioField, TextAreaField, EmailField
from wtforms.validators import DataRequired, Length, NumberRange, Email, NoneOf


class UserForm(FlaskForm):
    # Campo de texto
    username = StringField('Nombre de usuario',
                           validators=[DataRequired("Este campo es obligatorio"), Length(min=3, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                           description='Ingresa tu nombre de usuario')

    # Campo de email
    email = EmailField('Email',
                        validators=[DataRequired("Este campo es obligatorio"), Email("El campo debe ser un correo electrónico"), Length(max=100, message="No debe exceder %(max)d caracteres")],
                        description='ejemplo@correo.com')

    # Campo de contraseña
    password = PasswordField('Contraseña',
                             validators=[DataRequired("Este campo es obligatorio"), Length(min=8, max=32, message="Debe tener entre %(min)d y %(max)d caracteres")],
                             description='Mínimo 8 caracteres')

    # Campo numérico
    age = IntegerField('Edad',
                       validators=[DataRequired("Este campo es obligatorio"), NumberRange(min=18, max=99, message="Debe estar entre %(min)d y %(max)d años")],
                       description='Edad en años')

    # Campo select
    country = SelectField('País',
                          choices=[('', 'Selecciona un país'),
                                   ('ar', 'Argentina'),
                                   ('mx', 'México'),
                                   ('es', 'España')],
                          validators=[DataRequired("Este campo es obligatorio")])

    # Campo radio
    gender = RadioField('Género',
                        choices=[('m', 'Masculino'),
                                 ('f', 'Femenino'),
                                 ('o', 'Otro')],
                        validators=[DataRequired("Este campo es obligatorio"), NoneOf(['m'], message="Selecciona otra opción")])

    # Campo archivo
    avatar = FileField('Avatar',
                       validators=[FileAllowed(['jpg', 'png', 'gif', 'pdf'], 'Solo imágenes')])

    # Campo textarea
    bio = TextAreaField('Biografía',
                        validators=[Length(max=500, message="No debe exceder %(max)d caracteres")],
                        description='Cuéntanos sobre ti')