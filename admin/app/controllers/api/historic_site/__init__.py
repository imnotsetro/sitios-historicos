from flask import Blueprint

api_sites_bp = Blueprint("api_sites", __name__, url_prefix="/api/sites")

from app.controllers.api.historic_site.index import index
from app.controllers.api.historic_site.show import show
from app.controllers.api.historic_site.reviews.index import index_reviews
from app.controllers.api.historic_site.reviews.create import create_reviews
from app.controllers.api.historic_site.reviews.delete import delete_reviews
from app.controllers.api.historic_site.reviews.index_latest import index_latest_reviews
from app.controllers.api.historic_site.reviews.update import update_reviews