from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Clase base para todos los modelos"""
    pass


def configure_soft_delete():
    """Configura el filtro automático de soft delete"""

    @event.listens_for(db.session, 'do_orm_execute')
    def add_deleted_filter(orm_execute_state):
        if (orm_execute_state.is_select and
                orm_execute_state.bind_mapper and
                hasattr(orm_execute_state.bind_mapper.class_, 'deleted') and
                not orm_execute_state.execution_options.get('include_deleted', False)):
            orm_execute_state.statement = orm_execute_state.statement.where(
                orm_execute_state.bind_mapper.class_.deleted == False
            )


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

            # Asegurar que PostGIS esté habilitado
            with db.engine.begin() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis_topology;"))
            print("✅ Extensiones PostGIS verificadas")

            # Importar modelos
            from app.database.models import user, tag, province, city, historic_site, feature_flag, conservation_status, site_category, action_type, site_history

            # Crear tablas
            db.create_all()
            print("🏗️ Tablas creadas/verificadas")

            # Datos iniciales
            from app.database.seeds import create_initial_data
            create_initial_data()
            print("🌱 Datos iniciales procesados")

            # Al final, después de create_initial_data():
            configure_soft_delete()
            print("🔒 Soft delete configurado")

        except Exception as e:
            print(f"❌ Error inicializando la base de datos: {e}")
            raise