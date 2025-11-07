from flask import Blueprint

api_bp = Blueprint("api", __name__, url_prefix="/api")

from app.controllers.api.historic_site import get_site
from app.controllers.api.historic_site import get_reviews
from app.controllers.api.historic_site import post_review
from app.controllers.api.historic_site import get_cover
from app.controllers.api.historic_site import get_images
from app.controllers.api.historic_site import get_site_index