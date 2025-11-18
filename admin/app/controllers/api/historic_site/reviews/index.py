from flask import jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controllers.api.historic_site import api_sites_bp
from app.database.models import FeatureFlag
from app.database.models.historic_site import HistoricSite
from app.database.models.review import Review

@api_sites_bp.get('/<int:site_id>/reviews')
@jwt_required(optional=True)
def index_reviews(site_id):
    '''Consulta y devuelve las reseñas paginadas de un sitio histórico.
    - Para usuarios no autenticados: solo reseñas aceptadas
    - Para usuarios autenticados: reseñas aceptadas + su propia reseña (si existe)
    '''
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    user_id = get_jwt_identity()

    flag_status = FeatureFlag.is_flag_enabled('reviews_enabled')
    if flag_status:
        maintenance_msg = "Las reseñas están temporalmente deshabilitadas por mantenimiento"
        return jsonify({"error": maintenance_msg, "maintenance": True}), 503

    try:
        sitio = HistoricSite.find(site_id)
        if not sitio:
            return jsonify({"error": "Sitio histórico no encontrado"}), 404

        from app.database.models.review_status import ReviewStatus

        # Obtener reseñas aceptadas (paginadas)
        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return jsonify({
                'reviews': [],
                'page': page,
                'per_page': per_page,
                'total': 0,
                'total_pages': 0,
                'has_next': False,
                'has_prev': False
            }), 200

        # Query base para reseñas aceptadas
        query = sitio.reviews.filter(Review.status_id == accepted_status.id)

        # Contar total de aceptadas
        total_accepted = query.count()

        # Paginar reseñas aceptadas
        offset = (page - 1) * per_page
        accepted_reviews = (query
                            .order_by(Review.created_at.desc())
                            .limit(per_page)
                            .offset(offset)
                            .all())

        # Convertir a diccionarios
        reviews_dict = []
        for review in accepted_reviews:
            reviews_dict.append({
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

        # Si hay usuario logueado, verificar si tiene una reseña propia (pendiente o rechazada)
        user_review = None
        if user_id:
            user_review = Review.find_by_user_and_site(user_id, site_id)

            # Si existe y NO está aceptada, agregarla al inicio
            if user_review and not user_review.is_accepted():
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
                # Insertar al inicio
                reviews_dict.insert(0, user_review_dict)

        # Calcular información de paginación (solo cuenta reseñas aceptadas)
        total_pages = max(1, (total_accepted + per_page - 1) // per_page)

        response = {
            'reviews': reviews_dict,
            'page': page,
            'per_page': per_page,
            'total': total_accepted,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }

        return jsonify(response), 200

    except Exception as e:
        print(f"Error en get_reviews: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500