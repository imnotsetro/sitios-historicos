from flask import Blueprint, flash, url_for, redirect, request
from sqlalchemy import select

from app.database.database import db, Base
from app.database.models.tag import Tag

tag_update_bp = Blueprint("tag_update_controller", __name__, url_prefix="/tag")

@tag_update_bp.route("/", methods=["GET", "POST"])
def tag_update():

    if request.method == 'POST':
        tag_id = request.form.get('tag_id')
        stmt = select(Tag).where(Tag.id == tag_id)
        tag = db.session.execute(stmt).scalar_one_or_none()

    return redirect(url_for('tag_index.tag_index'))