from flask import flash, url_for, redirect, request, render_template

from app.controllers.tag import tag_bp
from app.database.models.tag import Tag, TagNameNotAvailableError, TagNameUnmodifiedError
from app.forms.tag.update import TagUpdateForm


@tag_bp.route("/update/<int:tag_id>", methods=["GET", "POST"])
def update(tag_id):
    tag = Tag.find(tag_id)

    if request.method == "GET":
        form = TagUpdateForm(obj=tag)  # precarga id y name
        return render_template("tag/update.html", form=form, tag=tag)

    # POST
    form = TagUpdateForm(request.form)

    try:
        Tag.update(form)
        flash("Tag modificado correctamente.", "success")
        return redirect(url_for("tag.index"))

    except TagNameNotAvailableError as error:
        flash("El nombre del tag ya existe.", "danger")
        return render_template("tag/update.html", form=form, tag=tag)

    except TagNameUnmodifiedError as e:
        flash("El nombre del tag no ha sido modificado.", "warning")
        return render_template("tag/update.html", form=form, tag=tag)

    except Exception as e:
        # Captura cualquier otro error inesperado
        flash(f"Ocurrió un error inesperado: {str(e)}", "danger")
        return render_template("tag/update.html", form=form, tag=tag)