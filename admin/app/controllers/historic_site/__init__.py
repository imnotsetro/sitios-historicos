from flask import Blueprint

historic_site_bp = Blueprint("historic_site", __name__, url_prefix="/historic-site")

from app.controllers.historic_site.create import create
from app.controllers.historic_site.show import show
from app.controllers.historic_site.validate import validate, approve, reject
from app.controllers.historic_site.index import index
from app.controllers.historic_site.export import export
from app.controllers.historic_site.update import update
from app.controllers.historic_site.delete import delete
from app.controllers.historic_site.restore import restore