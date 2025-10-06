from flask import flash, session, jsonify
from app.database.models.historic_site import HistoricSite
from app.controllers.historic_site import historic_site_bp




@historic_site_bp.post("/<int:site_id>/delete")
def delete(site_id: int):
    site = HistoricSite.find(site_id)
    user_id = session.get('user_id')

    if not site:
        flash("Sitio histórico no encontrado.", "error")
        return jsonify({'success': False}), 404

    try:
        name = site.name
        site.soft_delete(user_id)
        flash(f"Sitio histórico '{name}' eliminado correctamente.", "success")
        return jsonify({'success': True})
    except ValueError as e:
        flash(f"Error al eliminar el sitio histórico: {str(e)}", "danger")
        return jsonify({'success': False}), 400