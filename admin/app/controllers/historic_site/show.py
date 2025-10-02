# show.py
from flask import Blueprint, render_template, abort
from app.database.database import db
from app.database.models.historic_site import HistoricSite

historic_site_show_blueprint = Blueprint(
    "historic_site_show", __name__, url_prefix="/historic_site"
)

@historic_site_show_blueprint.route("/<int:site_id>, methods=['GET']")
def show(site_id):
    # Buscar el sitio histórico por ID
    site = db.session.get(HistoricSite, site_id)
    if not site:
        abort(404, description="Sitio histórico no encontrado")

    # Renderizar la vista del detalle (ej: historic_site/show.html)
    return render_template("historic_site/show.html", site=site)
