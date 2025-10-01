from flask import Blueprint, render_template, request, url_for
from app.database.models.tag import Tag

tag_index_blueprint = Blueprint("tag_index", __name__, url_prefix="/tag")

@tag_index_blueprint.get('/')
def tag_index():
    # Parametros a enviar
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', type=str, default=None)
    order_by = request.args.get('order_by', 'name')
    order_direction = request.args.get('order_direction', 'asc')

    # Usar el metodo search_tags con filtro
    pagination = Tag.search_tags(name=q, page=page, per_page=25, order_by=order_by, order_direction=order_direction)
    tags = pagination.items

    return render_template(
        'tag/index.html',
        tags=tags,
        pagination=pagination,
        search_query=q,
        order_by=order_by,
        order_direction=order_direction
    )