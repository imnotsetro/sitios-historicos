from flask import Blueprint

api_reviews_bp = Blueprint("api_reviews", __name__, url_prefix="/api/reviews")

from app.controllers.api.reviews.index import index