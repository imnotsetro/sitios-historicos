from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controllers.api.historic_site import api_sites_bp
from app.database.models import FeatureFlag
from app.database.models.historic_site import HistoricSite
from app.database.models.review import Review

@api_sites_bp.get('/<int:site_id>/reviews/latest')
@jwt_required(optional=True)
def index_latest_reviews(site_id):
    '''Consulta y devuelve las ultimas reseñas de un sitio histórico.'''

    flag_status = FeatureFlag.is_flag_enabled('reviews_enabled')
    if flag_status:
        maintenance_msg = "Las reseñas están temporalmente deshabilitadas por mantenimiento"
        return jsonify({"error": maintenance_msg, "maintenance": True}), 503

    site = HistoricSite.find(site_id)
    if not site:
        return jsonify({"error": "Sitio histórico no encontrado"}), 404

    user_id = get_jwt_identity()
    if(not user_id):
        user_id_number = -1
    else:
        user_id_number = user_id

    # Obtener las últimas reseñas aceptadas
    latest_reviews = site.get_latest_reviews(limit=3)

    # Convertir a diccionarios
    latest_reviews_dict = []
    for review in latest_reviews:
        if int(review.public_user_id) != int(user_id_number):
            latest_reviews_dict.append({
                'id': review.id,
                'rating': review.rating,
                'comment': review.comment,
                'user_name': review.get_user_name(),
                'user_avatar': review.get_user_avatar(),
                'status': 'aceptada',
                'created_at': review.created_at.isoformat(),
                'updated_at': review.updated_at.isoformat(),
                'is_own': str(review.public_user_id) == str(user_id) if user_id else False
            })

    # Obtener el número de reseñas totales aceptadas del sitio historico
    total_acepted_reviews = len(site.get_accepted_reviews())


    # Si hay usuario logueado, verificar si tiene una reseña propia (pendiente o rechazada)
    user_review = None
    if user_id:
        user_review = Review.find_by_user_and_site(user_id, site_id)

        if user_review:
            user_review_dict = {
                'id': user_review.id,
                'rating': user_review.rating,
                'comment': user_review.comment,
                'user_name': user_review.get_user_name(),
                'user_avatar': user_review.get_user_avatar(),
                'status': user_review.status.name,
                'rejection_reason': user_review.rejection_reason,
                'created_at': user_review.created_at.isoformat(),
                'updated_at': user_review.updated_at.isoformat(),
                'is_own': True
            }

    try:
        return jsonify({
            "latest_reviews": latest_reviews_dict,
            "total_accepted_reviews": total_acepted_reviews,
            "user_review": user_review_dict if user_review  else None
        })
    except Exception as e:
        print(str(e))
        return jsonify({"error": "Error al procesar las reseñas", "details": str(e)}), 500