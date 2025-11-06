from flask import render_template, request, session
from app.controllers.review import review_bp
from app.database.models.review import Review
from app.database.models.user import User
from app.database.models.historic_site import HistoricSite
from app.database.models.public_user import PublicUser
from app.database.models.review_status import ReviewStatus
from datetime import datetime

@review_bp.get("/")
def index():
    # Get search parameters
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', type=str, default=None)
    user_email = request.args.get('user_email', type=str, default=None)
    status = request.args.get('status', type=str)
    site_id = request.args.get('site_id', type=int)
    rating = request.args.get('rating', type=int)
    date_from = request.args.get('date_from', type=str)
    date_to = request.args.get('date_to', type=str)

    # Filtro de incluir eliminados
    include_deleted = request.args.get('include_deleted', '0') == '1'
    # Get order parameters
    order_by = request.args.get('order_by', 'created_at')
    order_direction = request.args.get('order_direction', 'desc')

    # Validate order fields
    valid_order_fields = ['created_at', 'rating']
    if order_by not in valid_order_fields:
        order_by = 'created_at'

    if order_direction not in ['asc', 'desc']:
        order_direction = 'desc'



    # Convert dates if they exist
    date_from_obj = datetime.strptime(date_from, '%Y-%m-%d') if date_from else None
    date_to_obj = datetime.strptime(date_to, '%Y-%m-%d') if date_to else None

    # Get permissions
    user = User.find_by_id(session['user_id'])
    can_delete = user.has_permission('review_delete')

    # Get reviews paginated
    # Note: This should be implemented in the Review model
    pagination = Review.search_reviews(
        text=q,
        user_email=user_email,
        status=status,
        site_id=site_id,
        rating=rating,
        date_from=date_from_obj,
        date_to=date_to_obj,
        page=page,
        per_page=25,
        order_by=order_by,
        order_direction=order_direction,
        include_deleted=include_deleted



    )

    sites = pagination.items

    # Get all review statuses for the filter
    statuses = ReviewStatus.get_all()



    # Build active filters for the view
    active_filters = {
        'q': q,
        'user_email': user_email,
        'status': status,
        'site_id': site_id,
        'date_from': date_from,
        'date_to': date_to,
        'rating': rating,
        'include_deleted': '1' if include_deleted else '0',
        'order_by': order_by,
        'order_direction': order_direction

    }

    return render_template(
        "review/index.html",
        sites=sites,
        pagination=pagination,

        statuses=statuses,
        active_filters=active_filters,
        can_delete=can_delete
    )
