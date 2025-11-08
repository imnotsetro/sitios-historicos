from flask import Blueprint

api_auth_bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")

from app.controllers.api.auth.login import login
from app.controllers.api.auth.callback import callback
from app.controllers.api.auth.user import user
from app.controllers.api.auth.logout import logout
