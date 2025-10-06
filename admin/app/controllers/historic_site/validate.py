from flask import render_template, redirect, url_for, flash
from sqlalchemy import select

from app.controllers.historic_site import historic_site_bp
from app.database.database import db
from app.database.models.historic_site import HistoricSite

@historic_site_bp.get("/validate")
def validate():
    """Muestra la lista de sitios históricos que están pendientes de validación (is_visible=False)"""
    sites = HistoricSite.search_sites(is_visible=False, force_limit=False, per_page=9999).items
    return render_template("historic_site/validate.html", sites=sites)

@historic_site_bp.post("/validate/<int:site_id>/approve")
def approve(site_id):
    """Aprueba un sitio histórico, cambiando su is_visible a True"""
    site = HistoricSite.find(site_id)
    if site:
        HistoricSite.toggle_visible(site)
    flash("El sitio ha sido aceptado.", "success")
    return redirect(url_for("historic_site.validate"))

@historic_site_bp.post("/validate/<int:site_id>/reject")
def reject(site_id):
    """Rechaza un sitio histórico, eliminándolo de la base de datos"""
    site = HistoricSite.find(site_id)
    if site:
        HistoricSite.delete(site)
    flash("El sitio ha sido rechazado y eliminado.", "success")
    return redirect(url_for("historic_site.validate"))
