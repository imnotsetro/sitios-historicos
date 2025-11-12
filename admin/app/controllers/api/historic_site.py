from flask import jsonify, request
from app.controllers.api import api_bp
from app.database.models.historic_site import HistoricSite
from app.database.models.review import Review
from app.database.models.site_image import SiteImage
from app.database.models.city import City
from app.database.models.tag import Tag
from app.database.models.province import Province


@api_bp.get('/sites/<int:site_id>')
def get_site(site_id):
    '''Consulta y devuelve un sitio histórico por su ID.'''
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


@api_bp.get('/sites/<int:site_id>/reviews')
def get_reviews(site_id):
    '''Consulta y devuelve las reseñas paginadas de un sitio histórico.
    - Para usuarios no autenticados: solo reseñas aceptadas
    - Para usuarios autenticados: reseñas aceptadas + su propia reseña (si existe)
    '''
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    user_id = request.args.get('user_id')  # ID del usuario logueado (opcional)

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


@api_bp.get('/sites/<int:site_id>/reviews/can-review')
def can_user_review(site_id):
    '''Verifica si un usuario público puede crear una reseña para un sitio.
    Solo puede crear UNA reseña por sitio. Si ya existe (en cualquier estado), no puede crear otra.
    '''
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({"error": "Faltan parámetros"}), 400

    try:
        # Buscar si existe alguna reseña del usuario para este sitio
        existing_review = Review.find_by_user_and_site(user_id, site_id)

        if existing_review:
            # Ya existe una reseña, no puede crear otra
            return jsonify({
                "can_review": False,
                "existing_status": existing_review.status.name,
                "review_id": existing_review.id
            }), 200

        # No existe reseña, puede crear una
        return jsonify({"can_review": True}), 200

    except Exception as e:
        print(f"Error en can_user_review: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500


@api_bp.post('/sites/<int:site_id>/reviews')
def post_review(site_id):
    '''Crea una nueva reseña para un sitio histórico.
    Solo permite UNA reseña por usuario/sitio.
    '''

    if not request.is_json:
        return jsonify({"error": "El cuerpo de la solicitud debe estar en formato JSON"}), 400

    try:
        data = request.get_json()
        user_id = data.get('userID')
        rating = data.get('rating')
        comment = data.get('comment')

        # Validar datos requeridos
        if not all([user_id, rating, comment]):
            return jsonify({"error": "Faltan datos requeridos"}), 400

        # Verificar si ya existe una reseña (en cualquier estado)
        existing_review = Review.find_by_user_and_site(user_id, site_id)

        if existing_review:
            # En caso de existir, la actualiza
            existing_review.update(rating,comment)
            return jsonify({"success": True, "message": "Reseña actualizada exitosamente"}), 201

        # Crear la reseña (ya valida internamente)
        Review.create(rating, comment, user_id, site_id)

        return jsonify({"success": True, "message": "Reseña creada exitosamente"}), 201

    except ValueError as e:
        # Errores de validación del modelo
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        print(f"Error en post_review: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500

@api_bp.delete('/sites/<int:site_id>/reviews/<int:review_id>')
def delete_review(site_id,review_id):
    '''Elimina una reseña de un sitio histórico.'''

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
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500

@api_bp.get('/sites/<int:site_id>/images/cover')
def get_cover(site_id):
    '''Devuelve la imagen de portada de un sitio histórico por su ID.'''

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


@api_bp.get('/sites/<int:site_id>/images')
def get_images(site_id):
    '''Devuelve todas las imágenes de un sitio histórico por su ID.'''

    try:
        images = SiteImage.find_by_site(site_id)
        images_dict = [image.to_dict() for image in images]
        return jsonify(images_dict), 200
    except Exception as e:
        print(f"Error en get_images: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500


@api_bp.get('/sites')
def get_site_index():
    '''Consulta y devuelve una lista paginada de sitios históricos con filtros, ordenamiento y búsqueda por proximidad.'''
    # Parámetros de paginación
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 12))

    # Parámetros de filtros
    # Parámetros de filtros
    text = request.args.get('text', None)
    city = request.args.get('city', None)
    province_id = request.args.get('province_id', None)
    tags_param = request.args.get('tags', None)
    favorites = request.args.get('favorites', 'false').lower() == 'true'
    user_id = request.args.get('user_id', None)

    # Parámetros de búsqueda por proximidad
    proximity_lat = request.args.get('proximity_lat', None)
    proximity_lng = request.args.get('proximity_lng', None)
    proximity_radius = request.args.get('proximity_radius', None)

    # Parámetros de ordenamiento
    order_by = request.args.get('order_by', 'created_at')
    order_direction = request.args.get('order_direction', 'desc').lower()

    # Validar parámetros de ordenamiento
    valid_order_fields = ['created_at', 'name', 'reviews_average']
    if order_by not in valid_order_fields:
        order_by = 'created_at'

    if order_direction not in ['asc', 'desc']:
        order_direction = 'desc'

    # Procesar tags (vienen como string separado por comas)
    tags = None
    if tags_param:
        try:
            tags = [int(tag_id) for tag_id in tags_param.split(',') if tag_id.strip()]
        except ValueError:
            pass

    # Convertir province_id a int si existe
    if province_id:
        try:
            province_id = int(province_id)
        except ValueError:
            province_id = None

    # Convertir parámetros de proximidad (solo si están presentes)
    use_proximity = False
    if proximity_lat and proximity_lng and proximity_radius:
        try:
            proximity_lat = float(proximity_lat)
            proximity_lng = float(proximity_lng)
            proximity_radius = float(proximity_radius)
            use_proximity = True
        except (ValueError, TypeError):
            proximity_lat = None
            proximity_lng = None
            proximity_radius = None
            use_proximity = False

    try:
        # Obtener datos para los selectores
        province_list = Province.get_all()
        tags_list = Tag.get_all_tags()

        # Llamar a search_sites con parámetros opcionales de proximidad
        pagination = HistoricSite.search_sites(
            latitude=proximity_lat if use_proximity else None,
            longitude=proximity_lng if use_proximity else None,
            radius_km=proximity_radius if use_proximity else None,
            text=text,
            city=city,
            province_id=province_id,
            tags=tags,
            page=page,
            per_page=per_page,
            is_visible=True,
            order_by=order_by,
            order_direction=order_direction,
            favorites_by_user_id=int(user_id) if (favorites and user_id) else None
        )

        sitios = pagination.items
        sitios_dict = [sitio.to_dict(include_relations=True) for sitio in sitios]

        # Agregar imagen de portada y estadísticas
        for i, sitio in enumerate(sitios):
            # Imagen de portada
            images = SiteImage.find_by_site(sitio.id)
            if images:
                cover_image = next((img for img in images if img.is_cover), images[0])
                sitios_dict[i]['image_url'] = cover_image.url if hasattr(cover_image,
                                                                         'url') else cover_image.to_dict().get('url')
            else:
                sitios_dict[i]['image_url'] = None

            # Agregar estadísticas de reviews
            if 'reviews_average' not in sitios_dict[i]:
                sitios_dict[i]['reviews_average'] = sitio.reviews_average if hasattr(sitio,
                                                                                     'reviews_average') else sitio.get_reviews_average()
            if 'reviews_count' not in sitios_dict[i]:
                sitios_dict[i]['reviews_count'] = sitio.reviews_count if hasattr(sitio,
                                                                                 'reviews_count') else sitio.get_reviews_count()

        # Preparar datos de provincias y tags para los selectores
        provinces_dict = [{'id': p.id, 'name': p.name} for p in province_list]
        tags_dict = [{'id': t.id, 'name': t.name} for t in tags_list]

        # Construir respuesta
        response = {
            'sites': sitios_dict,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'total_pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev,
            'provinces': provinces_dict,
            'tags': tags_dict,
            'order_by': order_by,
            'order_direction': order_direction,
            'proximity_search': use_proximity
        }

        return jsonify(response), 200
    except Exception as e:
        print(f"Error en get_site_index: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500