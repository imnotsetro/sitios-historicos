from flask import flash, session, jsonify
from app.database.models.historic_site import HistoricSite
from app.controllers.historic_site import historic_site_bp

@historic_site_bp.post("/<int:site_id>/restore")
def restore(site_id: int):
    site = HistoricSite.find(site_id, True)
    user_id = session.get('user_id')

    if not site:
        flash("Sitio histórico no encontrado.", "error")
        return jsonify({'success': False}), 404

    try:
        name = site.name
        site.restore(user_id)
        flash(f"Sitio histórico '{name}' restaurado correctamente.", "success")
        return jsonify({'success': True})
    except ValueError as e:
        flash(f"Error al restaurar el sitio histórico: {str(e)}", "danger")
        return jsonify({'success': False}), 400