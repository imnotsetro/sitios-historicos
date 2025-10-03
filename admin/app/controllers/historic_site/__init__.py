from flask import Blueprint

historic_site_bp = Blueprint("historic_site", __name__, url_prefix="/historic-site")

from app.controllers.historic_site.create import create
from app.controllers.historic_site.index import index