from flask import Blueprint

user_bp = Blueprint("user", __name__, url_prefix="/user")

from app.controllers.user.index import index
from app.controllers.user.create import create
from app.controllers.user.update import update
from app.controllers.user.block import block
from app.controllers.user.block import unblock
from app.controllers.user.profile import profile