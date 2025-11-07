from flask import render_template, request
from app.controllers.review import review_bp
from app.database.models.review import Review
from app.database.models.review_status import ReviewStatus


@review_bp.route("/", methods=["GET"])
def index():
    """
    Muestra todas las reseñas con filtros, ordenamiento y paginación
    """
    # Recopilar parámetros de filtrado desde el request
    filters = {
        'status': request.args.get('status', ''),
        'site': request.args.get('site', type=int),
        'rating': request.args.get('rating', type=int),
        'date_from': request.args.get('date_from', ''),
        'date_to': request.args.get('date_to', ''),
        'user': request.args.get('user', '')
    }

    # Parámetros de ordenamiento
    sort_by = request.args.get('sort_by', 'date')
    sort_order = request.args.get('sort_order', 'desc')

    # Parámetros de paginación
    page = request.args.get('page', 1, type=int)
    per_page = 25

    # Obtener reseñas filtradas desde el modelo (TODA LA LÓGICA EN EL MODELO)
    result = Review.get_filtered_reviews(
        filters=filters,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        per_page=per_page
    )

    # Obtener datos auxiliares para los filtros (TAMBIÉN DESDE EL MODELO)
    all_sites = Review.get_all_sites_for_filter()
    all_statuses = ReviewStatus.get_all()

    # Renderizar la vista con todos los datos
    return render_template(
        "review/index.html",
        reviews=result['reviews'],
        all_sites=all_sites,
        all_statuses=all_statuses,
        # Filtros actuales (para mantener estado en el formulario)
        status_filter=filters['status'],
        site_filter=filters['site'],
        rating_filter=filters['rating'],
        date_from=filters['date_from'],
        date_to=filters['date_to'],
        user_filter=filters['user'],
        # Ordenamiento actual (para mantener estado)
        sort_by=sort_by,
        sort_order=sort_order,
        # Paginación
        page=page,
        per_page=per_page,
        total_reviews=result['total_reviews'],
        total_pages=result['total_pages']
    )