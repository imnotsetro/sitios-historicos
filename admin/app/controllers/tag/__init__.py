from flask import Blueprint

tag_bp = Blueprint("tag", __name__, url_prefix="/tag")

from app.controllers.tag.create import create
from app.controllers.tag.index import index
from app.controllers.tag.update import update
from app.controllers.tag.delete import delete