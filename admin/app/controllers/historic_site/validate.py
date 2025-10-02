# validate.py
from flask import Blueprint, render_template, redirect, url_for
from sqlalchemy import select
from app.database.database import db
from app.database.models.historic_site import HistoricSite

historic_site_validate_blueprint = Blueprint(
    "historic_site_validate", __name__, url_prefix="/historic_site"
)

@historic_site_validate_blueprint.get("/validate")
def validate():
    sites = db.session.execute(
        select(HistoricSite).where(HistoricSite.is_visible == False, HistoricSite.deleted == False)
    ).scalars().all()
    return render_template("historic_site/validate.html", sites=sites)

@historic_site_validate_blueprint.post("/validate/<int:site_id>/approve")
def approve(site_id):
    site = db.session.get(HistoricSite, site_id)
    if site:
        site.is_visible = True
        db.session.commit()
    return redirect(url_for("historic_site_validate.validate"))

@historic_site_validate_blueprint.post("/validate/<int:site_id>/reject")
def reject(site_id):
    site = db.session.get(HistoricSite, site_id)
    if site:
        site.deleted = True
        db.session.commit()
    return redirect(url_for("historic_site_validate.validate"))
