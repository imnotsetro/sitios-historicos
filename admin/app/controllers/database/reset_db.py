from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
import os

# Crear el blueprint
reset_db_bp = Blueprint('reset_db', __name__, url_prefix='/admin')


@reset_db_bp.route('/78deb2a6-84cc-434f-9dbc-d819bc20baff')
def reset_db_page():
    """Página para mostrar el formulario de reset de base de datos"""
    return render_template('reset_db.html')


@reset_db_bp.route('/78deb2a6-84cc-434f-9dbc-d819bc20baff', methods=['POST'])
def reset_db():
    """Endpoint para ejecutar el reset de base de datos"""

    if current_app.config['ENV'] == 'development':
        try:
            from app.database.database import db
            import psycopg2

            # Obtener datos de conexión directamente desde el engine de SQLAlchemy
            url = db.engine.url
            db_name = url.database
            db_user = url.username
            db_password = url.password
            db_host = url.host
            db_port = url.port or 5432

            print(f"🔍 Conectando como: {db_user}@{db_host}:{db_port}")

            # IMPORTANTE: Cerrar la sesión actual de Flask ANTES de terminar conexiones
            print("🔒 Cerrando sesión de Flask-SQLAlchemy...")
            db.session.commit()  # Commit cualquier transacción pendiente
            db.session.close()
            db.session.remove()

            # Invalidar TODAS las conexiones del pool
            print("🔌 Invalidando pool de conexiones...")
            db.engine.dispose()

            print("🔍 Identificando conexiones activas...")
            # Usar psycopg2 directamente FUERA del contexto de Flask
            conn = psycopg2.connect(
                dbname='postgres',
                user=db_user,
                password=db_password,
                host=db_host,
                port=db_port
            )
            conn.autocommit = True
            cursor = conn.cursor()

            # Primero, ver qué conexiones están abiertas
            cursor.execute("""
                SELECT 
                    pid,
                    usename,
                    application_name,
                    client_addr,
                    client_hostname,
                    client_port,
                    state,
                    query,
                    backend_start,
                    state_change,
                    wait_event_type,
                    wait_event,
                    backend_type
                FROM pg_stat_activity
                WHERE datname = %s
                AND pid <> pg_backend_pid()
                ORDER BY backend_start
            """, (db_name,))

            connections = cursor.fetchall()
            print(f"📊 Conexiones activas encontradas: {len(connections)}")
            for conn_info in connections:
                pid, user, app_name, client, hostname, port, state, query, start, state_change, wait_type, wait_event, backend = conn_info
                print(f"  - PID: {pid}")
                print(f"    Usuario: {user}")
                print(f"    Aplicación: '{app_name}'")
                print(f"    Cliente: {client}:{port}")
                print(f"    Hostname: {hostname}")
                print(f"    Estado: {state}")
                print(f"    Backend Type: {backend}")
                print(f"    Wait Event: {wait_type}/{wait_event}")
                print(f"    Query: {query[:200] if query else 'None'}...")
                print(f"    Iniciada: {start}")
                print(f"    Último cambio: {state_change}")
                print()

            # Ahora verifiquemos cuántas conexiones tiene el pool de SQLAlchemy
            print(f"🔧 Estado del pool de SQLAlchemy:")
            print(f"    Pool size: {db.engine.pool.size()}")
            print(f"    Checked out: {db.engine.pool.checkedout()}")
            print(f"    Overflow: {db.engine.pool.overflow()}")
            print(f"    Checkedin: {db.engine.pool.checkedin()}")
            print()

            print("⚡ Terminando todas las conexiones activas...")
            # Terminar solo conexiones externas (como PyCharm)
            # Excluir conexiones del contenedor web (172.27.0.3)
            cursor.execute("""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = %s
                AND pid <> pg_backend_pid()
                AND client_addr::text NOT LIKE '172.27.0.%%'
            """, (db_name,))

            cursor.close()
            conn.close()

            print("✅ Conexiones terminadas")

            # Ahora sí, trabajar con Flask-SQLAlchemy con conexiones limpias
            with current_app.app_context():
                print("🗑️ Eliminando todas las tablas...")
                db.drop_all()

                print("🏗️ Creando todas las tablas...")
                from app.database.models import (user, tag, province, city,
                    historic_site, feature_flag, conservation_status,
                    site_category, action_type, site_history)
                db.create_all()

                print("🌱 Creando datos iniciales...")
                from app.database.seeds import create_initial_data
                create_initial_data()

                print("✅ Reset completado exitosamente")

                # Commit final
                db.session.commit()

            # Cerrar y remover la sesión ANTES de retornar
            # Esto evita que Flask intente hacer rollback en el teardown
            db.session.close()
            db.session.remove()

            flash('Base de datos reiniciada y tablas creadas exitosamente.', 'success')
            return redirect(url_for('reset_db.reset_db_page'))

        except Exception as e:
            print(f"❌ Error completo: {type(e).__name__}: {e}")
            import traceback
            print(traceback.format_exc())

            # Rollback en caso de error
            try:
                db.session.rollback()
            except:
                pass

            flash(f'Error al reiniciar la base de datos: {e}', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

    # En producción, requiere clave de seguridad
    elif current_app.config['ENV'] == 'production':
        # Obtener la clave del formulario
        provided_key = request.form.get('reset_key')

        if not provided_key:
            flash('Clave requerida para reiniciar base de datos en producción', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

        # Obtener la clave maestra desde variable de entorno
        master_key = "bjkfeb43FDW892e45&/%4ndw"

        if not master_key:
            flash('Clave maestra no configurada en el servidor', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

        # Verificar la clave
        if provided_key != master_key:
            flash('Clave incorrecta - Acceso denegado', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

        # Si la clave es correcta, proceder con el reinicio
        try:
            from app.database.database import db
            import psycopg2

            # Obtener datos de conexión directamente desde el engine de SQLAlchemy
            url = db.engine.url
            db_name = url.database
            db_user = url.username
            db_password = url.password
            db_host = url.host
            db_port = url.port or 5432

            print(f"🔍 Conectando como: {db_user}@{db_host}:{db_port}")

            # IMPORTANTE: Cerrar la sesión actual de Flask ANTES de terminar conexiones
            print("🔒 Cerrando sesión de Flask-SQLAlchemy...")
            db.session.commit()
            db.session.close()
            db.session.remove()

            # Invalidar TODAS las conexiones del pool
            print("🔌 Invalidando pool de conexiones...")
            db.engine.dispose()

            print("🔍 Identificando conexiones activas...")
            # Usar psycopg2 directamente FUERA del contexto de Flask
            conn = psycopg2.connect(
                dbname='postgres',
                user=db_user,
                password=db_password,
                host=db_host,
                port=db_port
            )
            conn.autocommit = True
            cursor = conn.cursor()

            # Primero, ver qué conexiones están abiertas
            cursor.execute("""
                SELECT
                    pid,
                    usename,
                    application_name,
                    client_addr,
                    client_hostname,
                    client_port,
                    state,
                    query,
                    backend_start,
                    state_change,
                    wait_event_type,
                    wait_event,
                    backend_type
                FROM pg_stat_activity
                WHERE datname = %s
                AND pid <> pg_backend_pid()
                ORDER BY backend_start
            """, (db_name,))

            connections = cursor.fetchall()
            print(f"📊 Conexiones activas encontradas: {len(connections)}")
            for conn_info in connections:
                pid, user, app_name, client, hostname, port, state, query, start, state_change, wait_type, wait_event, backend = conn_info
                print(f"  - PID: {pid}")
                print(f"    Usuario: {user}")
                print(f"    Aplicación: '{app_name}'")
                print(f"    Cliente: {client}:{port}")
                print(f"    Hostname: {hostname}")
                print(f"    Estado: {state}")
                print(f"    Backend Type: {backend}")
                print(f"    Wait Event: {wait_type}/{wait_event}")
                print(f"    Query: {query[:200] if query else 'None'}...")
                print(f"    Iniciada: {start}")
                print(f"    Último cambio: {state_change}")
                print()

            # Ahora verifiquemos cuántas conexiones tiene el pool de SQLAlchemy
            print(f"🔧 Estado del pool de SQLAlchemy:")
            print(f"    Pool size: {db.engine.pool.size()}")
            print(f"    Checked out: {db.engine.pool.checkedout()}")
            print(f"    Overflow: {db.engine.pool.overflow()}")
            print(f"    Checkedin: {db.engine.pool.checkedin()}")
            print()

            print("⚡ Terminando todas las conexiones activas...")
            # Terminar solo conexiones externas (como PyCharm)
            # Excluir conexiones del contenedor web (172.27.0.3)
            cursor.execute("""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = %s
                AND pid <> pg_backend_pid()
                AND client_addr::text NOT LIKE '172.27.0.%%'
            """, (db_name,))

            cursor.close()
            conn.close()

            print("✅ Conexiones terminadas")

            # SQLAlchemy ya está registrado, solo usarlo directamente
            with current_app.app_context():
                db.drop_all()

                # Importar modelos para que SQLAlchemy los conozca
                from app.database.models import user, tag, province, city, historic_site, feature_flag, \
                    conservation_status, site_category, action_type, site_history
                db.create_all()

                from app.database.seeds import create_initial_data
                create_initial_data()

                # Commit final
                db.session.commit()

            # Cerrar y remover la sesión ANTES de retornar
            db.session.close()
            db.session.remove()

            flash('Base de datos reiniciada exitosamente en producción', 'success')
            return redirect(url_for('reset_db.reset_db_page'))
        except Exception as e:
            print(f"❌ Error completo: {type(e).__name__}: {e}")
            import traceback
            print(traceback.format_exc())

            # Limpieza en caso de error
            try:
                db.session.rollback()
            except:
                pass

            flash(f'Error al reiniciar la base de datos: {e}', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

    else:
        flash('Entorno no reconocido', 'error')
        return redirect(url_for('reset_db.reset_db_page'))