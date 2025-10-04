from flask import Blueprint

tag_bp = Blueprint("tag", __name__, url_prefix="/tag")

from app.controllers.tag.create import create
from app.controllers.tag.index import index