from flask import Blueprint, Response, request, flash
from app.database.models.historic_site import HistoricSite
from app.database.database import db
import pandas as pd
import io
from datetime import datetime
from app.controllers.historic_site import historic_site_bp


@historic_site_bp.route('/export')
def export():
    # Tomar parámetros que vengan en la URL
    q = request.args.get('q')
    city = request.args.get('city')
    province_id = request.args.get('province_id', type=int)
    conservation_status_id = request.args.get('conservation_status_id', type=int)
    category_id = request.args.get('category_id', type=int)
    tag_ids = request.args.getlist('tag_ids', type=int)

    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    is_visible = request.args.get('is_visible')
    is_visible_bool = True if is_visible == '1' else False if is_visible == '0' else None

    order_by = request.args.get('order_by', 'created_at')
    order_direction = request.args.get('order_direction', 'desc')

    # Llamar al search_sites pero sin paginación (queremos todos para el CSV)
    results = HistoricSite.search_sites(
        text=q,
        city=city,
        province_id=province_id,
        tags=tag_ids if tag_ids else None,
        conservation_status_id=conservation_status_id,
        category_id=category_id,
        date_from=date_from,
        date_to=date_to,
        is_visible=is_visible_bool,
        order_by=order_by,
        order_direction=order_direction,
        page=1,
        per_page=99999, # Un número grande para traer todos
        force_limit=False
    )
    sites = results.items if hasattr(results, 'items') else results

    # Convertir a diccionarios (Tipo de dato compatible con Dataframes)
    data = [site.to_dict(include_relations=True) for site in sites]

    # Convertir a Dataframes
    df = pd.DataFrame(data)

    # Definir columnas esperadas
    columns = ["id", "name", "brief_description", "city", "province",
               "latitude", "longitude", "conservation_status", "created_at", "tags"]

    # Si no hay datos, crear un DataFrame vacío con esas columnas
    if df.empty:
        df_subset = pd.DataFrame(columns=columns)
    else:
        # Solo tomar las columnas que existan (evita KeyError si cambia el modelo)
        df_subset = df.reindex(columns=columns)

    # Exportar como csv para descarga
    buffer = io.StringIO()
    df_subset.to_csv(buffer, index=False, sep=",", encoding="utf-8")
    csv_data = buffer.getvalue()
    buffer.close()

    # Generar nombre de archivo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"sitios_{timestamp}.csv"

    # Generar la descarga
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment;filename={filename}"
        }
    )

