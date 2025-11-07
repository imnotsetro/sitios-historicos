from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SelectMultipleField, FloatField, IntegerField, \
    MultipleFileField, HiddenField
from wtforms.validators import DataRequired, Optional, Length, NumberRange, ValidationError
from datetime import datetime


class HistoricSiteForm(FlaskForm):
    """Formulario para crear/editar sitios históricos"""

    # Información básica
    name = StringField(
        'Nombre del sitio',
        validators=[
            DataRequired("Este campo es obligatorio"),
            Length(max=200, message="El nombre no puede exceder 200 caracteres")
        ],
        description='Cabildo'
    )

    brief_description = TextAreaField(
        'Descripción breve',
        validators=[
            DataRequired("Este campo es obligatorio"),
            Length(max=500, message="La descripción breve no puede exceder 500 caracteres")
        ],
        render_kw={"rows": 3, "data-autosize": "1"},
        description='Edificio histórico del gobierno fundamental para la independencia de Argentina.'
    )

    full_description = TextAreaField(
        'Descripción completa',
        validators=[DataRequired("Este campo es obligatorio")],
        render_kw={"rows": 5, "data-autosize": "1"},
        description='El Cabildo fue la sede del ayuntamiento durante la época colonial. Desempeñó un papel fundamental en la Revolución de Mayo de 1810, que condujo a la independencia de Argentina.'
    )

    # Ubicación
    province = SelectField(
        'Provincia',
        choices=[],
        coerce=int,
        validators=[
            DataRequired("Debe seleccionar una provincia"),
            NumberRange(min=1, message="Debe seleccionar una provincia")
        ]
    )

    city = SelectField(
        'Ciudad',
        choices=[],
        coerce=int,
        validators=[DataRequired("Debe seleccionar una ciudad")]
    )

    latitude = FloatField(
        'Latitud',
        validators=[
            DataRequired("Ingresar latitud"),
            NumberRange(min=-90, max=90, message="La latitud debe estar entre -90 y 90")
        ]
    )

    longitude = FloatField(
        'Longitud',
        validators=[
            DataRequired("Ingresar longitud"),
            NumberRange(min=-180, max=180, message="La longitud debe estar entre -180 y 180")
        ]
    )

    # Detalles adicionales
    inauguration_year = IntegerField(
        'Año de Inauguración',
        validators=[
            DataRequired("Ingresar año de inauguración"),
            NumberRange(
                min=1500,
                max=datetime.now().year,
                message=f"El año debe estar entre 1500 y {datetime.now().year}"
            )
        ],
        description='1810'
    )

    category_id = SelectField(
        'Categoría',
        choices=[],
        coerce=int,
        validators=[DataRequired("Debe seleccionar una categoría")]
    )

    conservation_status_id = SelectField(
        'Estado de Conservación',
        choices=[],
        coerce=int,
        validators=[DataRequired("Debe seleccionar un estado de conservación")]
    )

    tag_ids = SelectMultipleField(
        'Tags',
        choices=[],
        coerce=int
    )

    # Imágenes - Campo oculto para almacenar metadatos de imágenes
    images_metadata = HiddenField('Metadatos de imágenes')