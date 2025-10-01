from flask_wtf import FlaskForm
from wtforms import StringField, HiddenField
from wtforms.validators import DataRequired, Length, Regexp

class TagUpdateForm(FlaskForm):
    id = HiddenField("id")
    name = StringField('Nombre del tag', validators=[DataRequired("Este campo es obligatorio."), Length(min=3, max=50),
                        Regexp(r'^[a-zA-Z]+$', message="No se permiten números, espacios, ni caracteres especiales.")],
                        description="Modificar tag.")
    slug = StringField('Slug del tag', description="Modificar tag.")