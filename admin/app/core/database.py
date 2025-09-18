from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Clase base para todos los modelos"""
    pass


# Instancia de SQLAlchemy
db = SQLAlchemy(model_class=Base)


def init_db(app):
    """
    Inicializa la base de datos y crea las tablas

    Args:
        app: Instancia de Flask
    """
    # Inicializar SQLAlchemy con la app (solo una vez)
    if 'sqlalchemy' not in app.extensions:
        db.init_app(app)
        print("🔗 SQLAlchemy inicializado")
    else:
        print("⏭️ SQLAlchemy ya estaba inicializado")

    with app.app_context():
        try:
            # Test de conexión
            connection = db.engine.connect()
            connection.close()
            print("✅ Conexión a PostgreSQL exitosa")

            # Importar modelos
            from .models import user, tag, historic_site, feature_flag

            # Crear tablas
            db.create_all()
            print("🏗️ Tablas creadas/verificadas")

            # Datos iniciales
            from .seeds import create_initial_data
            create_initial_data()
            print("🌱 Datos iniciales procesados")

        except Exception as e:
            print(f"❌ Error inicializando la base de datos: {e}")
            raise