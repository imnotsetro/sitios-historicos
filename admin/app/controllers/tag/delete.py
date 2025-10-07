from flask import flash, url_for, redirect, request

from app.controllers.tag import tag_bp
from app.database.database import db
from app.database.models.tag import Tag

@tag_bp.post("/")
def delete():
    tag_id = request.form.get('tag_id')
    try:
        Tag.__delete__(tag_id)
    except Exception as e:
        db.session.rollback()
        flash(str(e), "alert")

    return redirect(url_for('tag.index'))