from flask import jsonify
from app.controllers.api.historic_site import api_sites_bp
from app.database.models.historic_site import HistoricSite

@api_sites_bp.get('/<int:id>')
def show(id):
    '''Consulta y devuelve un sitio histórico por su ID.'''
    try:
        sitio = HistoricSite.find(id, include_stats=True)
        if sitio:
            data = sitio.to_dict(include_relations=True)
            # Agregar el promedio de calificaciones
            data['reviews_average'] = sitio.reviews_average if hasattr(sitio,
                                                                       'reviews_average') else sitio.get_reviews_average()
            data['reviews_count'] = sitio.reviews_count if hasattr(sitio,
                                                                   'reviews_count') else sitio.get_reviews_count()
            return jsonify(data), 200
        return jsonify({"error": "Sitio histórico no encontrado"}), 404
    except Exception as e:
        print(f"Error en get_site: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500