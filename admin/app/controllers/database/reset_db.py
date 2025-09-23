# blueprints/reset_db.py
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
import os

# Crear el blueprint
reset_db_bp = Blueprint('reset_db', __name__, url_prefix='/admin')


@reset_db_bp.route('/reset-database')
def reset_db_page():
    """Página para mostrar el formulario de reset de base de datos"""
    return render_template('reset_db.html')


@reset_db_bp.route('/reset-database', methods=['POST'])
def reset_db():
    """Endpoint para ejecutar el reset de base de datos"""

    # En desarrollo, permite el acceso directo
    if current_app.config['ENV'] == 'development':
        try:
            # Importar solo lo necesario
            from admin.app.database.database import db

            # SQLAlchemy ya está registrado, solo usarlo directamente
            with current_app.app_context():
                print("🗑️ Eliminando todas las tablas...")
                db.drop_all()

                print("🏗️ Creando todas las tablas...")
                # Importar modelos para que SQLAlchemy los conozca
                from admin.app.database.models import user, tag, province, city, historic_site, feature_flag, \
                    conservation_status, site_category, action_type, site_history
                db.create_all()

                print("🌱 Creando datos iniciales...")
                from admin.app.database.seeds import create_initial_data
                create_initial_data()

                print("✅ Reset completado exitosamente")

            flash('Base de datos reiniciada y tablas creadas exitosamente.', 'success')
            return redirect(url_for('reset_db.reset_db_page'))

        except Exception as e:
            print(f"❌ Error completo: {type(e).__name__}: {e}")
            import traceback
            print(traceback.format_exc())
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
        master_key = "clavesupersecreta1234"

        if not master_key:
            flash('Clave maestra no configurada en el servidor', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

        # Verificar la clave
        if provided_key != master_key:
            flash('Clave incorrecta - Acceso denegado', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

        # Si la clave es correcta, proceder con el reinicio
        try:
            from admin.app.database.database import db

            # SQLAlchemy ya está registrado, solo usarlo directamente
            with current_app.app_context():
                db.drop_all()

                # Importar modelos para que SQLAlchemy los conozca
                from admin.app.database.models import user, tag, province, city, historic_site, feature_flag, \
                    conservation_status, site_category, action_type, site_history
                db.create_all()

                from admin.app.database.seeds import create_initial_data
                create_initial_data()

            flash('Base de datos reiniciada exitosamente en producción', 'success')
            return redirect(url_for('reset_db.reset_db_page'))
        except Exception as e:
            print(f"❌ Error completo: {type(e).__name__}: {e}")
            import traceback
            print(traceback.format_exc())
            flash(f'Error al reiniciar la base de datos: {e}', 'error')
            return redirect(url_for('reset_db.reset_db_page'))

    else:
        flash('Entorno no reconocido', 'error')
        return redirect(url_for('reset_db.reset_db_page'))