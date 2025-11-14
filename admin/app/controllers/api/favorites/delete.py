from flask import jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.controllers.api.favorites import api_favorites_bp
from app.database.models.favorite import Favorite


@api_favorites_bp.delete('/<int:site_id>')
@jwt_required()
def delete(site_id):
    """Elimina un sitio histórico de los favoritos del usuario."""
    user_id = get_jwt_identity()

    try:
        # Intentar eliminar el favorito
        removed = Favorite.remove_favorite(user_id, site_id)

        if removed:
            return jsonify({
                "success": True,
                "message": "Favorito eliminado exitosamente"
            }), 200
        else:
            return jsonify({
                "error": "El favorito no existe",
                "message": "No se encontró este sitio en tus favoritos"
            }), 404

    except Exception as e:
        print(f"Error en delete_favorite: {str(e)}")
        return jsonify({
            "error": "Error interno del servidor",
            "details": str(e)
        }), 500