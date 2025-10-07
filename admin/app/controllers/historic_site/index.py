from flask import render_template, request, session
from app.controllers.historic_site import historic_site_bp
from app.database.models import User
from app.database.models.historic_site import HistoricSite
from app.database.models.conservation_status import ConservationStatus
from app.database.models.site_category import SiteCategory
from app.database.models.tag import Tag
from app.database.models.province import Province
from datetime import datetime


@historic_site_bp.get("/")
def index():
    # Obtener parámetros de búsqueda
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', type=str, default=None)
    city = request.args.get('city', type=str, default=None)
    province_id = request.args.get('province_id', type=int, default=None)
    conservation_status_id = request.args.get('conservation_status_id', type=int, default=None)
    category_id = request.args.get('category_id', type=int, default=None)
    tag_ids = request.args.getlist('tag_ids', type=int)

    # Permiso de delete del usuario
    user = User.find_by_id(session['user_id'])
    can_delete = user.has_permission('historic_site_delete')

    # Filtros de fecha
    date_from = request.args.get('date_from', type=str, default=None)
    date_to = request.args.get('date_to', type=str, default=None)

    # Convertir fechas si existen
    date_from_obj = datetime.strptime(date_from, '%Y-%m-%d') if date_from else None
    date_to_obj = datetime.strptime(date_to, '%Y-%m-%d') if date_to else None

    # Filtro de visibilidad
    is_visible = request.args.get('is_visible', type=str, default=None)
    is_visible_bool = None
    if is_visible == '1':
        is_visible_bool = True
    elif is_visible == '0':
        is_visible_bool = False

    # Filtro de incluir eliminados
    include_deleted = request.args.get('include_deleted', '0') == '1'

    # Orden
    order_by = request.args.get('order_by', type=str, default='created_at')
    order_direction = request.args.get('order_direction', type=str, default='desc')

    # Validar orden
    valid_order_fields = ['created_at', 'name', 'city']
    if order_by not in valid_order_fields:
        order_by = 'created_at'

    if order_direction not in ['asc', 'desc']:
        order_direction = 'desc'

    # Realizar búsqueda
    pagination = HistoricSite.search_sites(
        text=q,
        city=city,
        province_id=province_id,
        tags=tag_ids if tag_ids else None,
        conservation_status_id=conservation_status_id,
        category_id=category_id,
        date_from=date_from_obj,
        date_to=date_to_obj,
        is_visible=is_visible_bool,
        page=page,
        per_page=25,
        order_by=order_by,
        order_direction=order_direction,
        include_deleted=include_deleted
    )

    sites = pagination.items

    # Obtener datos para los selectores
    provinces = Province.get_all()
    conservation_statuses = ConservationStatus.get_all()
    categories = SiteCategory.get_all()
    tags = Tag.get_all_tags()

    # Construir filtros activos para la vista
    active_filters = {
        'q': q,
        'city': city,
        'province_id': province_id,
        'conservation_status_id': conservation_status_id,
        'category_id': category_id,
        'tag_ids': tag_ids,
        'date_from': date_from,
        'date_to': date_to,
        'is_visible': is_visible,
        'order_by': order_by,
        'order_direction': order_direction,
        'include_deleted': '1' if include_deleted else '0'
    }

    return render_template(
        "historic_site/index.html",
        sites=sites,
        pagination=pagination,
        provinces=provinces,
        conservation_statuses=conservation_statuses,
        categories=categories,
        tags=tags,
        active_filters=active_filters,
        can_delete=can_delete
    )