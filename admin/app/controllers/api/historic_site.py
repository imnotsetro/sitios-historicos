from flask import jsonify, request
from app.controllers.api import api_bp
from app.database.models.historic_site import HistoricSite
from app.database.models.review import Review
from app.database.models.site_image import SiteImage

@api_bp.get('/site/get')
def get_site():
    '''Consulta y devuelve un sitio histórico por su ID.'''
    site_id = request.args.get('site_id')
    try:
        sitio = HistoricSite.find(site_id, include_stats=True)
        if sitio:
            data = sitio.to_dict(include_relations=True)
            # Agregar el promedio de calificaciones
            data['reviews_average'] = sitio.reviews_average if hasattr(sitio,
                                                                       'reviews_average') else sitio.get_reviews_average()
            data['reviews_count'] = sitio.reviews_count if hasattr(sitio,
                                                                   'reviews_count') else sitio.get_reviews_count()
            return jsonify(data), 200
        return jsonify({"error": "Sitio histórico no encontrado"}), 404
    except Exception as e:
        print(f"Error en get_site: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500


@api_bp.get('/site/reviews')
def get_reviews():
    '''Consulta y devuelve las reseñas paginadas y aprobadas de un sitio histórico por su ID.'''
    site_id = request.args.get('site_id')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))

    try:
        sitio = HistoricSite.find(site_id)
        if not sitio:
            return jsonify({"error": "Sitio histórico no encontrado"}), 404

        # Obtener las reseñas paginadas
        reviews_page = sitio.get_reviews_paginated(
            page=page,
            per_page=per_page,
            status='aceptada'
        )

        # Convertir los objetos Review a diccionarios
        reviews_dict = [
            {
                'id': review.id,
                'rating': review.rating,
                'comment': review.comment,
                'user_name': review.get_user_name(),
                'user_avatar': review.get_user_avatar(),
                'created_at': review.created_at.isoformat(),
                'updated_at': review.updated_at.isoformat()
            }
            for review in reviews_page['data']
        ]

        # Construir la respuesta
        response = {
            'reviews': reviews_dict,
            'page': reviews_page['page'],
            'per_page': reviews_page['per_page'],
            'total': reviews_page['total'],
            'total_pages': reviews_page['total_pages'],
            'has_next': reviews_page['has_next'],
            'has_prev': reviews_page['has_prev']
        }

        return jsonify(response), 200

    except Exception as e:
        print(f"Error en get_reviews: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500


@api_bp.post('/site/reviews/create')
def post_review():
    '''Crea una nueva reseña para un sitio histórico.'''

    if request.is_json:
        data = request.get_json()
        Review.create(data['rating'], data['comment'], data['userID'], data['siteID'])
        return jsonify({"success": True}), 201
    else:
        return jsonify({"error": "El cuerpo de la solicitud debe estar en formato JSON"}), 400


@api_bp.get('/site/image/cover')
def get_cover():
    '''Devuelve la imagen de portada de un sitio histórico por su ID.'''

    site_id = request.args.get('site_id')

    try:
        cover_image = SiteImage.get_cover_image(site_id)
        if cover_image:
            return jsonify(cover_image.to_dict()), 200
        return jsonify({"error": "Imagen de portada no encontrada"}), 404
    except Exception as e:
        print(f"Error en get_cover: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500


@api_bp.get('/site/images/get')
def get_images():
    '''Devuelve todas las imágenes de un sitio histórico por su ID.'''

    site_id = request.args.get('site_id')

    try:
        images = SiteImage.find_by_site(site_id)
        images_dict = [image.to_dict() for image in images]
        return jsonify(images_dict), 200
    except Exception as e:
        print(f"Error en get_images: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500