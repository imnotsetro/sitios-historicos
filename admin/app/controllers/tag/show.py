from flask import Blueprint, render_template

from app.database.models import tag

tag_show_blueprint = Blueprint("tag_show", __name__, url_prefix="/tag")

# BD simulada para mostrar tags
tags_Example = [
    {"name": "Museo Nacional", "slug":"museo-nacional", "id":1},
    {"name": "Estadio De Futbol", "slug":"estadio-de-futbol", "id":2},
    {"name": "Restaurante", "slug":"restaurante", "id":3},
]

@tag_show_blueprint.route('/<int:tag_id>', methods=['GET'])
def show(tag_id):
    tag = tags_Example[tag_id - 1]
    return render_template('tag_show.html', tag=tag)