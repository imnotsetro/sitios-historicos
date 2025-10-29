from flask import jsonify, request
from app.controllers.api import api_bp
from app.database.models.historic_site import HistoricSite

@api_bp.get('/site/get')
def get_site():
    '''Consulta y devuelve un sitio histórico por su ID.'''
    site_id = request.args.get('site_id')
    try:
        sitio = HistoricSite.find(site_id)
        if sitio:
            data = sitio.to_dict(include_relations=True)
            return jsonify(data), 200
        return jsonify({"error": "Sitio histórico no encontrado"}), 404
    except Exception as e:
        print(f"Error en get_site: {str(e)}")  # Log del error
        import traceback
        traceback.print_exc()  # Muestra el traceback completo
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500