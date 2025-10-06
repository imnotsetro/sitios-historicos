from flask import Blueprint, flash, url_for, redirect, request
from sqlalchemy import select

from app.database.database import db, Base
from app.database.models.tag import Tag

tag_delete_bp = Blueprint("tag_delete_controller", __name__, url_prefix="/tag")

@tag_delete_bp.route("/", methods=["POST"])
def tag_delete():
    tag_id = request.form.get('tag_id')
    try:
        Tag.__delete__(tag_id)
    except Exception as e:
        db.session.rollback()
        flash(str(e), "alert")

    return redirect(url_for('tag_index.tag_index'))
