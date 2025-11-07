from flask import render_template, abort, request, session

from app.controllers.historic_site import historic_site_bp
from app.database.models.historic_site import HistoricSite
from app.database.models.site_history import SiteHistory
from app.database.models.site_image import SiteImage
from app.database.models.user import User


@historic_site_bp.get("/<int:site_id>")
def show(site_id):
    """
    Muestra los detalles de un sitio histórico

    Incluye:
    - Información básica del sitio
    - Imágenes asociadas (ordenadas por display_order)
    - Historial de cambios (si tiene permisos)
    """
    # Buscar el sitio histórico por ID
    site = HistoricSite.find(site_id)
    if not site:
        abort(404, description="Sitio histórico no encontrado")

    # Verificar si el usuario tiene permiso para ver el historial
    user = User.find_by_id(session.get('user_id'))
    can_view_history = user and user.has_permission('historic_site_history_index')

    history_pagination = None
    action_types = []
    users = []

    if can_view_history:
        # Obtener parámetros de filtro
        page = request.args.get('page', 1, type=int)
        filters = {
            'user_id': request.args.get('user_id', type=int),
            'action_type_id': request.args.get('action_type_id', type=int),
            'date_from': request.args.get('date_from'),
            'date_to': request.args.get('date_to')
        }

        # Obtener historial paginado con filtros usando el modelo
        history_pagination = SiteHistory.get_site_history_paginated(
            site_id=site_id,
            page=page,
            per_page=25,
            **filters
        )

        # Obtener listas para los filtros desde el modelo
        action_types = SiteHistory.get_action_types_for_site(site_id)
        users = SiteHistory.get_users_for_site(site_id)

    return render_template(
        "historic_site/show.html",
        site=site,
        history_pagination=history_pagination,
        can_view_history=can_view_history,
        action_types=action_types,
        users=users,
        current_filters={
            'user_id': request.args.get('user_id', type=int),
            'action_type_id': request.args.get('action_type_id', type=int),
            'date_from': request.args.get('date_from', ''),
            'date_to': request.args.get('date_to', '')
        }
    )