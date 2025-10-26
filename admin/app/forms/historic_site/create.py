from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SelectMultipleField, FloatField, IntegerField, MultipleFileField
from wtforms.validators import DataRequired, Optional, Length, NumberRange

class HistoricSiteForm(FlaskForm):
    # Básicos
    name = StringField('Nombre del sitio', validators=[DataRequired("Este campo es obligatorio")],
                       description='Cabildo')

    brief_description = TextAreaField('Description breve', validators=[DataRequired("Este campo es obligatorio")],
                                      render_kw={"rows": 3, "data-autosize": "1"},
                                      description='Edificio histórico del gobierno fundamental para la independencia de Argentina.')

    full_description = TextAreaField('Description completa', render_kw={"rows": 5, "data-autosize": "1"},
                                     description='El Cabildo fue la sede del ayuntamiento durante la época colonial. Desempeñó un papel fundamental en la Revolución de Mayo de 1810, que condujo a la independencia de Argentina. El edificio ha sido restaurado y ahora funciona como museo en el que se exhiben objetos de la época.')

    images = MultipleFileField('Imagenes del sitio',
                               validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Solo imágenes')],
                               render_kw={"multiple": True})

    province = SelectField('Provincia', choices=[], coerce=int,
                           validators=[DataRequired("Debe seleccionar una provincia"),
                                       NumberRange(min=1, message="Debe seleccionar una provincia")])

    city = SelectField('Ciudad', choices=[], coerce=int, validators=[DataRequired("Debe seleccionar una ciudad")])

    latitude = FloatField('Latitud', validators=[DataRequired("Ingresar latitud"), NumberRange(min=-90, max=90,
                                                                                               message="La latitud debe estar entre -90 y 90")])

    longitude = FloatField('Longitud', validators=[DataRequired("Ingresar longitud")])

    inauguration_year = IntegerField('Año de Inauguración', description='1810')

    category_id = SelectField('Categoria', choices=[], coerce=int,
                              validators=[DataRequired("Debe seleccionar una categoria")])

    conservation_status_id = SelectField('Estado de Conservacion', coerce=int,
                                         validators=[DataRequired("Debe seleccionar un estado de conservación")])

    tag_ids = SelectMultipleField('Tags', choices=[], coerce=int)
