from flask import render_template, abort

from app.controllers.historic_site import historic_site_bp
from app.database.database import db
from app.database.models.historic_site import HistoricSite

@historic_site_bp.get("/<int:site_id>")
def show(site_id):
    # Buscar el sitio histórico por ID
    site = db.session.get(HistoricSite, site_id)
    if not site:
        abort(404, description="Sitio histórico no encontrado")

    # Renderizar la vista del detalle (ej: historic_site/show.html)
    return render_template("historic_site/show.html", site=site)