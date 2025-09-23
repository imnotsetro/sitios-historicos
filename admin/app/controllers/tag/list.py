from flask import Blueprint, render_template, request, url_for
from app.database.models.tag import Tag

tag_list_blueprint = Blueprint("tag", __name__, url_prefix="/tag")

@tag_list_blueprint.route('/', methods=['GET'])
def tag_list():
    # Página actual desde query string (default = 1)
    page = request.args.get('page', 1, type=int)

    # Paginación: 20 registros por página
    pagination = Tag.search_tags(page=page, per_page=20)

    # Items de la página actual
    tags = pagination.items

    return render_template(
        'index_tags.html',
        tags=tags,
        pagination=pagination
    )