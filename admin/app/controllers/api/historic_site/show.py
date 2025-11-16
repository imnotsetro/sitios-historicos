from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.controllers.api.historic_site import api_sites_bp
from app.database.models import Tag
from app.database.models.historic_site import HistoricSite
from app.database.models.favorite import Favorite


@api_sites_bp.get('/<int:id>')
@jwt_required(optional=True)
def show(id):
    '''Consulta y devuelve un sitio histórico por su ID con información de favorito si el usuario está autenticado.'''
    try:
        # Verificar si hay un JWT válido (sin forzar autenticación)
        user_id = get_jwt_identity()

        # Obtener el sitio
        sitio = HistoricSite.find(id, include_stats=True)
        if not sitio:
            return jsonify({"error": "Sitio histórico no encontrado"}), 404

        # Construir respuesta
        data = sitio.to_dict(include_relations=True)

        # Convertir los tags (lista de nombres) en {id, name}
        if "tags" in data and isinstance(data["tags"], list):
            tags_nuevos = []
            for tag_name in data["tags"]:
                tag_entidad = Tag.find_by_name(tag_name)
                if tag_entidad:
                    tags_nuevos.append({
                        "id": tag_entidad.id,
                        "name": tag_entidad.name
                    })
            data["tags"] = tags_nuevos

        # Agregar estadísticas de reviews
        data['reviews_average'] = sitio.reviews_average if hasattr(sitio,
                                                                   'reviews_average') else sitio.get_reviews_average()
        data['reviews_count'] = sitio.reviews_count if hasattr(sitio, 'reviews_count') else sitio.get_reviews_count()

        # Agregar información de favorito si el usuario está autenticado
        if user_id:
            is_favorite = Favorite.find_favorite(user_id, id) is not None
            data['is_favorite'] = is_favorite
            data['favorites_count'] = Favorite.count_site_favorites(id)
        else:
            data['is_favorite'] = False
            data['favorites_count'] = Favorite.count_site_favorites(id)

        return jsonify(data), 200

    except Exception as e:
        print(f"Error en get_site: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor", "details": str(e)}), 500