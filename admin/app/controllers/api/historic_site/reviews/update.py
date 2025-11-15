from flask import jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controllers.api.historic_site import api_sites_bp
from app.database.models import FeatureFlag
from app.database.models.historic_site import HistoricSite
from app.database.models.review import Review

@api_sites_bp.put('/<int:site_id>/reviews/')
@jwt_required()
def update_reviews(site_id,):
    '''Actualiza la reseña propia de un sitio histórico.'''

    flag_status = FeatureFlag.is_flag_enabled('reviews_enabled')
    if flag_status:
        maintenance_msg = "Las reseñas están temporalmente deshabilitadas por mantenimiento"
        return jsonify({"error": maintenance_msg, "maintenance": True}), 503


    if not request.is_json:
        return jsonify({"error": "El cuerpo de la solicitud debe estar en formato JSON"}), 400

    try:
        data = request.get_json()
        rating = data.get('rating')
        comment = data.get('comment')

        user_id = get_jwt_identity()

        # Validar datos requeridos
        if not all([rating, comment]):
            return jsonify({"error": "Faltan datos requeridos"}), 400

        # Buscar la reseña existente
        review = Review.find_by_user_and_site(user_id, site_id)
        if not review:
            return jsonify({"error": "Reseña no encontrada para el usuario y sitio especificados"}), 404

        # Actualizar la reseña (ya valida internamente)
        review.update(rating, comment)

        return jsonify({"success": True, "message": "Reseña actualizada exitosamente"}), 200

    except ValueError as e:
        # Errores de validación del modelo
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        print(f"Error en update_reviews: {str(e)}")
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500