from flask import jsonify

from app.controllers.api.historic_site import api_sites_bp
from app.database.models import FeatureFlag
from app.database.models.review import Review

@api_sites_bp.delete('/<int:site_id>/reviews/<int:review_id>')
def delete_reviews(site_id,review_id):
    '''Elimina una reseña de un sitio histórico.'''

    flag_status = FeatureFlag.is_flag_enabled('reviews_enabled')
    if flag_status:
        maintenance_msg = "Las reseñas están temporalmente deshabilitadas por mantenimiento"
        return jsonify({"error": maintenance_msg, "maintenance": True}), 503

    try:
        # Buscar la reseña
        review = Review.find_by_id(review_id)

        if not review or review.historic_site_id != site_id:
            return jsonify({"error": "Reseña no encontrada"}), 404

        # Eliminar la reseña
        review.delete()
        return jsonify({"success": True, "message": "Reseña eliminada exitosamente"}), 200

    except Exception as e:
        print(f"Error en delete_review: {str(e)}")
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500