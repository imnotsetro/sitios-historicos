from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, IntegerField, SelectField, RadioField, TextAreaField, EmailField, FloatField, BooleanField
from wtforms.validators import DataRequired, Length, NumberRange, Email, NoneOf, AnyOf, Regexp, Optional, EqualTo, URL, ValidationError
import re

class TagCreateForm(FlaskForm):
    name = StringField('Nombre del tag', validators=[DataRequired("Este campo es obligatorio."), Length(min=3, max=50),
                        Regexp(r'^[a-zA-Z\s]+$', message="No se permiten números ni caracteres especiales.")],
                        description="Museo Nacional")