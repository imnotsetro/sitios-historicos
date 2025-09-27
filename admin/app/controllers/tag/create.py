from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from app.database.models.tag import Tag
from app.forms.tag.create import TagCreateForm
from app.database.database import db


tag_create_blueprint = Blueprint("tag_create", __name__, url_prefix="/tag")

@tag_create_blueprint.route('/create', methods=['GET', 'POST'])
def tag_create():
    form = TagCreateForm()

    # validar CSRF+campos
    if form.validate_on_submit():

        name = form.name.data

        # Preguntar si el tag ya existe
        if Tag.find_by_name(form.name.data):
            form.name.errors.append('El tag ingresado ya existe.')
            return render_template('tag/create.html', form=form), 400

        # Intentar añadir el tag a la BD
        try:
            new_tag = Tag(name=name)
            db.session.add(new_tag)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash("No fue posible crear el tag. Error interno.", "danger")
            return render_template('tag/create.html', form=form), 400

        flash("Tag creado correctamente.", "success")

        form = TagCreateForm(formdata=None)
        return render_template('tag/create.html', form=form)

    return render_template("/tag/create.html", form=form)