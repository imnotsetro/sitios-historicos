from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.controllers.api.historic_site import api_sites_bp
from app.database.models.historic_site import HistoricSite
from app.database.models.site_image import SiteImage
from app.database.models.tag import Tag
from app.database.models.province import Province

@api_sites_bp.get('/')
@jwt_required(optional=True)
def index():
    '''Consulta y devuelve una lista paginada de sitios históricos con filtros, ordenamiento y búsqueda por proximidad.'''
    # Parámetros de paginación
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 12))

    # Parámetros de filtros
    text = request.args.get('text', None)
    city = request.args.get('city', None)
    province_id = request.args.get('province_id', None)
    tags_param = request.args.get('tags', None)
    favorites = request.args.get('favorites', 'false').lower() == 'true'
    user_id = get_jwt_identity()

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