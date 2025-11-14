from flask import Blueprint

api_favorites_bp = Blueprint("api_favorites", __name__, url_prefix="/api/favorites")

from app.controllers.api.favorites.index import index
from app.controllers.api.favorites.create import create
from app.controllers.api.favorites.delete import delete