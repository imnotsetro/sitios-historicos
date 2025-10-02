from flask import Blueprint, Response
from app.database.models.historic_site import HistoricSite
from app.database.database import db
import pandas as pd
import io
from datetime import datetime

csv_export_blueprint = Blueprint("csv_export", __name__, url_prefix="/historic-site")

@csv_export_blueprint.get('/export')
def export_historic_sites():
    # Obtener el listado de los sitios historicos (TEMPORAL)
    sites = db.session.query(HistoricSite).all()

    # Convertir a diccionarios (Tipo de dato compatible con Dataframes)
    data = [site.to_dict(include_relations=True) for site in sites]

    # Convertir a Dataframes
    df = pd.DataFrame(data)

    # Extraer solo las columnas necesarias
    df_subset = df[["id","name","brief_description","city","province","latitude","longitude","conservation_status","created_at","tags"]]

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

