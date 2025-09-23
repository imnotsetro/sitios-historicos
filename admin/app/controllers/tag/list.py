from flask import Blueprint, render_template, request, url_for
from app.database.models.tag import Tag

tag_list_blueprint = Blueprint("tag", __name__, url_prefix="/tag")

@tag_list_blueprint.route('/', methods=['GET'])
def tag_list():
    # Página actual desde query string (default = 1)
    page = request.args.get('page', 1, type=int)
    # Texto de búsqueda desde el input
    q = request.args.get('q', type=str, default=None)

    # Usar el metodo search_tags con filtro
    pagination = Tag.search_tags(name=q, page=page, per_page=20)
    tags = pagination.items

    return render_template(
        'index_tags.html',
        tags=tags,
        pagination=pagination,
        search_query=q
    )