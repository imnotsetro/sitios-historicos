# app/controllers/historic_site/index.py
from flask import Blueprint, render_template, request

from app.database.models.historic_site import HistoricSite



historic_site_index_blueprint = Blueprint(
    "historic_site_index", __name__, url_prefix="/historic-site"
)

@historic_site_index_blueprint.get("/")
def index():
    page = request.args.get('page', 1,type= int)


    q = request.args.get('q', type=str, default=None)



    # Paginación (cap a 25 como en usuarios)
    pagination = HistoricSite.search_sites(q, page=page, per_page= 25)
    sites = pagination.items



    return render_template(
        "historic_site/index.html",
        sites=sites,
        pagination=pagination
    )