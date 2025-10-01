from flask import Blueprint, flash, url_for, redirect, request, render_template
from setuptools import errors
from sqlalchemy import select


from app.database.database import db, Base
from app.database.models.tag import Tag, TagNameNotAvailableError, TagNameUnmodifiedError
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

    try:
        Tag.update(form)
        return redirect(url_for("tag_index.tag_index"))

    except TagNameNotAvailableError as error:
        return render_template("tag/update.html", form=form)

    except TagNameUnmodifiedError as e:
        return render_template("tag/update.html", form=form)


    except Exception as e:
        # Captura cualquier otro error inesperado
        flash(f"Ocurrió un error inesperado: {str(e)}", "danger")
        return render_template("tag/update.html", form=form)
