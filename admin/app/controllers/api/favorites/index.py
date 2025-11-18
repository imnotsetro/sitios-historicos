from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.controllers.api.favorites import api_favorites_bp
from app.database.models.favorite import Favorite
from app.database.models.historic_site import HistoricSite


@api_favorites_bp.get('/')
@jwt_required()
def index():
    """Consulta y devuelve una lista paginada de sitios históricos favoritos del usuario."""
    user_id = get_jwt_identity()

    # Parámetros de paginación
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    order_direction = request.args.get('order_direction', 'desc').lower()

    # Validar parámetros
    if page < 1:
        return jsonify({"error": "El parámetro 'page' debe ser mayor a 0"}), 400

    try:
        # Usar search_sites con el filtro de favoritos del usuario
        pagination = HistoricSite.search_sites(
            page=page,
            per_page=per_page,
            is_visible=True,
            favorites_by_user_id=user_id,
            order_direction=order_direction
        )

        # Serializar sitios
        sites = [site.to_dict(include_relations=True) for site in pagination.items]

        response = {
            'sites': sites,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'total_pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }

        return jsonify(response), 200

    except Exception as e:
        print(f"Error en index_favorites: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": "Error interno del servidor",
            "details": str(e)
        }), 500