from flask import Blueprint, render_template

from admin.app.database.models import tag

tag_list_blueprint = Blueprint("tag", __name__, url_prefix="/tag")

# BD simulada para mostrar tags
tags_Example = [
    {"name": "Museo Nacional", "slug":"museo-nacional", "id":1},
    {"name": "Estadio De Futbol", "slug":"estadio-de-futbol", "id":2},
    {"name": "Restaurante", "slug":"restaurante", "id":3},
]

@tag_list_blueprint.route('/', methods=['GET'])
def tag():
    return render_template('index_tags.html', tags=tags_Example)