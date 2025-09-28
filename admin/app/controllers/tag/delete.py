from flask import Blueprint, flash, url_for, redirect, request
from sqlalchemy import select

from app.database.database import db, Base
from app.database.models.tag import Tag

tag_delete_bp = Blueprint("tag_delete_controller", __name__, url_prefix="/tag")

@tag_delete_bp.route("/", methods=["GET", "POST"])
def tag_delete():
    if request.method == 'POST':
        tag_id = request.form.get('tag_id')
        stmt = select(Tag).where(Tag.id == tag_id)
        tag = db.session.execute(stmt).scalar_one_or_none()

        if tag.can_be_deleted():
            db.session.delete(tag)
            db.session.commit()
        else:
            flash("El tag no puede ser eliminado porque tiene sitios asociados.","alert")

    return redirect(url_for('tag_index.tag_index'))