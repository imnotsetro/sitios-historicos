from flask import Blueprint, render_template


tag_list_blueprint = Blueprint("tag", __name__, url_prefix="/tag")

# BD simulada para mostrar tags
tags_Example = [
    {"name": "Museo Nacional", "slug":"museo-nacional"},
    {"name": "Estadio De Futbol", "slug":"estadio-de-futbol"},
    {"name": "Restaurante", "slug":"restaurante"},
]

@tag_list_blueprint.route('/', methods=['GET'])
def tag():
    return render_template('index_tags.html', tags=tags_Example)