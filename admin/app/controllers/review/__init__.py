from flask import Blueprint

review_bp = Blueprint("review", __name__, url_prefix="/review")

from app.controllers.review.index import index
from app.controllers.review.accept import accept
from app.controllers.review.reject import reject
from app.controllers.review.delete import delete
from app.controllers.review.show import show