from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.controllers.api.reviews import api_reviews_bp
from app.database.models import PublicUser
from app.database.models.review import Review


@api_reviews_bp.get('/')
@jwt_required()
def index():
    """
    Devuelve las reseñas (y por ende los sitios reseñados) del usuario autenticado
    """
    # Identidad del usuario desde el JWT (se asume email o username del PublicUser)
    user = get_jwt_identity()
    current_user_identifier = PublicUser.find_by_id(user).email

    # Parámetros de paginación
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=25, type=int)
    sort_order = request.args.get('sort', 'desc').lower()

    # Filtros: reseñas aceptadas del usuario actual
    filters = {
        'user': current_user_identifier
    }

    result = Review.get_filtered_reviews(
        filters=filters,
        sort_by='date',
        sort_order=sort_order,
        page=page,
        per_page=per_page
    )

    reviews = result['reviews']
    total_reviews = result['total_reviews']
    total_pages = result['total_pages']

    # Convertir a dict para la API (incluye nombre de sitio, usuario, etc.)
    reviews_dict = [
        review.to_dict(include_relations=True)
        for review in reviews
    ]

    response = {
        'reviews': reviews_dict,
        'page': page,
        'per_page': per_page,
        'total': total_reviews,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }

    return jsonify(response), 200
