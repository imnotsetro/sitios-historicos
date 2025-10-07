from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text, inspect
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


def has_initial_data():
    """
    Verifica si ya existen datos iniciales en la base de datos

    Returns:
        bool: True si ya hay datos, False si está vacía
    """
    try:
        # Importar un modelo clave para verificar
        from app.database.models.user import User

        # Verificar si hay al menos un registro
        result = db.session.execute(db.select(User).limit(1)).scalar_one_or_none()
        return result is not None
    except Exception as e:
        # Si hay error (ej: tabla no existe aún), asumir que no hay datos
        print(f"⚠️ No se pudo verificar datos iniciales: {e}")
        return False


def init_db(app):
    """
    Inicializa la base de datos y crea las tablas.
    Solo crea datos iniciales si no existen.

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
                # conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis_topology;"))
            print("✅ Extensiones PostGIS verificadas")

            # Importar modelos
            from app.database.models import user, tag, province, city, historic_site, feature_flag, conservation_status, \
                site_category, action_type, site_history

            # Crear tablas (siempre intenta crearlas)
            db.create_all()
            print("🏗️ Tablas creadas/verificadas")

            # Verificar si ya existen datos iniciales
            if has_initial_data():
                print("⏭️ Datos iniciales ya existen, omitiendo seed")
            else:
                print("🆕 No hay datos iniciales, ejecutando seeds...")
                # Datos iniciales
                from app.database.seeds import create_initial_data
                create_initial_data()
                print("🌱 Datos iniciales creados")

            # Configurar soft delete (siempre)
            configure_soft_delete()
            print("🔒 Soft delete configurado")

            print("✨ Inicialización completa")

        except Exception as e:
            print(f"❌ Error inicializando la base de datos: {e}")
            raise