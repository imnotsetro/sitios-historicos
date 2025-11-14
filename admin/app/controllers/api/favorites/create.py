from flask import jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.controllers.api.favorites import api_favorites_bp
from app.database.models.favorite import Favorite
from app.database.models.historic_site import HistoricSite


@api_favorites_bp.post('/<int:site_id>')
@jwt_required()
def create(site_id):
    """Agrega un sitio histórico a los favoritos del usuario."""
    user_id = get_jwt_identity()

    try:
        # Verificar que el sitio existe y es visible
        site = HistoricSite.find(site_id)
        if not site:
            return jsonify({
                "error": "Sitio no encontrado",
                "message": f"No existe un sitio histórico con ID {site_id}"
            }), 404

        if not site.is_visible:
            return jsonify({
                "error": "Sitio no disponible",
                "message": "Este sitio no está disponible públicamente"
            }), 403

        # Crear el favorito
        favorite = Favorite.add_favorite(user_id, site_id)

        return jsonify({
            "success": True,
            "message": "Favorito agregado exitosamente",
            "favorite": favorite.to_dict()
        }), 201

    except Exception as e:
        print(f"Error en create_favorite: {str(e)}")
        return jsonify({
            "error": "Error interno del servidor",
            "details": str(e)
        }), 500