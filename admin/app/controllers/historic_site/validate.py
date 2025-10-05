from flask import render_template, redirect, url_for, flash
from sqlalchemy import select

from app.controllers.historic_site import historic_site_bp
from app.database.database import db
from app.database.models.historic_site import HistoricSite

@historic_site_bp.get("/validate")
def validate():
    sites = db.session.execute(
        select(HistoricSite).where(HistoricSite.is_visible == False, HistoricSite.deleted == False)
    ).scalars().all()
    return render_template("historic_site/validate.html", sites=sites)

@historic_site_bp.post("/validate/<int:site_id>/approve")
def approve(site_id):
    site = db.session.get(HistoricSite, site_id)
    if site:
        site.is_visible = True
        db.session.commit()
    flash("El sitio ha sido aceptado.", "success")
    return redirect(url_for("historic_site.validate"))

@historic_site_bp.post("/validate/<int:site_id>/reject")
def reject(site_id):
    site = db.session.get(HistoricSite, site_id)
    if site:
        site.deleted = True
        db.session.commit()
    flash("El sitio ha sido rechazado y eliminado.", "success")
    return redirect(url_for("historic_site.validate"))
