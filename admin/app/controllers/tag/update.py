from flask import Blueprint, flash, url_for, redirect, request, render_template
from setuptools import errors
from sqlalchemy import select


from app.database.database import db, Base
from app.database.models.tag import Tag
from forms.tag.update import TagUpdateForm

tag_update_blueprint = Blueprint("tag_update_controller", __name__, url_prefix="/tag")

@tag_update_blueprint.get("/update/<int:tag_id>")
def tag_update_form(tag_id):
    tag = Tag.find(tag_id)
    form = TagUpdateForm(obj=tag)  # precarga id y name
    return render_template("tag/update.html", form=form, tag=tag)

@tag_update_blueprint.post("/update")
def tag_update():
    form = TagUpdateForm(request.form)
    tag = Tag.find(int(form.id.data))
    form.name.errors = []
    form.slug.errors = []

    name = form.name.data
    if Tag.name_available(name):
        tag.name = name
    else:
        form.name.errors.append('Nombre de tag no disponible.')
        if errors:
            return render_template("tag/update.html", form=form)

    candidate_slug = Tag.generate_slug(name)
    while not Tag.slug_available(candidate_slug) :
        candidate_slug += '_'
    tag.slug = candidate_slug

    db.session.add(tag)
    db.session.commit()

    return redirect(url_for("tag_index.tag_index"))
