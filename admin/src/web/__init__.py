from flask import Flask, render_template, flash, redirect, url_for, jsonify, request, session, abort
from datetime import datetime

from app.config import config
from app.controllers.database.reset_db import reset_db_bp
from app.database.database import init_db, db
from app.database.models import User
from app.database.models import FeatureFlag as feature_flag
from app.template_filters import input_filters, text_filters
from app.controllers.admin.feature_flags import feature_flags_blueprint
from app.controllers.tag.index import tag_index_blueprint
from app.controllers.user.create import user_create_blueprint
from app.controllers.user.index import user_index_blueprint
from app.controllers.user.block import user_block_blueprint
from app.controllers.user.update import user_update_blueprint
from app.controllers.user.profile import user_profile_blueprint
from app.controllers.historic_site import historic_site_bp
from src.web.handlers import error
from app.controllers.auth.login import login_bp
from app.controllers.tag.create import tag_create_blueprint
from app.controllers.historic_site.validate import historic_site_validate_blueprint
from app.controllers.historic_site.show import historic_site_show_blueprint
from src.web.handlers.error import register_error_handlers
from app.controllers.historic_site.csv_export import csv_export_blueprint
from src.web.handlers.error import register_error_handlers
from app.controllers.historic_site.validate import historic_site_validate_blueprint
from app.controllers.historic_site.show import historic_site_show_blueprint

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    input_filters.register_template_filters(app)
    text_filters.register_template_filters(app)

    register_error_handlers(app)

    init_db(app)

    @app.context_processor
    def inject_user_data():
        logged_in = 'user_id' in session
        first_name_initial = session['first_name'][0] if logged_in else None
        last_name_initial = session['last_name'][0] if logged_in else None

        is_system_admin = False
        user = None
        if logged_in:
            from app.database.models import User
            user = User.find_by_id(session['user_id'])
            is_system_admin = bool(user and user.is_system_admin)

        return {
            'is_authenticated': logged_in,
            'user': user if logged_in else None,
            'first_name' : session['first_name'] if logged_in else None,
            'last_name' : session['last_name'] if logged_in else None,
            'initials' : None if not logged_in else (first_name_initial + last_name_initial),
            'email' : session['email'] if 'user_id' in session else None,
            'is_system_admin': is_system_admin,
        }

    @app.before_request
    def require_login():
        """ Middleware para proteger rutas y manejar permisos

        - Permite acceso a recursos estáticos y a la API

        - Permite acceso a rutas exentas sin login

        - Verifica si el usuario está logueado y activo

        - Redirige al home si un usuario logueado intenta acceder al login

        - Verifica permisos del usuario para la ruta solicitada

        - Maneja modo mantenimiento si está activado
        """

        # Permitir acceso a recursos estáticos
        if request.endpoint in ['static', 'home'] or request.endpoint is None:
            return None

        # Permitir acceso a la url de API para la parte 2 (lo dejo ahora así no tengo dolores de cabeza en la próxima entrega)
        if request.path.startswith('/api/'):
            return None

        # En caso de no estar logueado
        if 'user_id' not in session:
            # Permitir acceso a rutas exentas
            if request.endpoint in ['loginController.login', 'setup_db', 'test_db', 'reset_db.reset_db_page', 'reset_db.reset_db', 'feature_flags.list_feature_flags', 'feature_flags.toggle_feature_flag']:
                return None
            # Otras rutas, a casa pete
            else:
                abort(404)

        user = User.find_by_id(session['user_id'])

        # Si no existe el usuario o no está activo, a casa pete
        if not user or not user.is_active:
            session.clear()
            abort(401)

        # Si ya inició sesión, su cuenta está activa y quiere acceder al login,
        # o es medio marmota o quiere hacer cosas que no debe. Al home directo.
        if request.endpoint == 'loginController.login':
            return redirect(url_for('home'))

        if request.endpoint == 'loginController.logout':
            return None

        # Si no tiene permisos, a casa pete.
        if not user.has_permission(request.endpoint.replace(".", "_")):
            abort(403)

        maintenance_mode = feature_flag.get_flag_by_name('admin_maintenance_mode')

        if maintenance_mode and maintenance_mode.is_enabled:
            abort(503, description=feature_flag.get_maintenance_message('admin_maintenance_mode'))

        return None

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    app.register_blueprint(feature_flags_blueprint)
    app.register_blueprint(user_create_blueprint)
    app.register_blueprint(user_index_blueprint)
    app.register_blueprint(user_block_blueprint)
    app.register_blueprint(tag_index_blueprint)
    app.register_blueprint(tag_create_blueprint)
    app.register_blueprint(user_update_blueprint)
    app.register_blueprint(user_profile_blueprint)
    app.register_blueprint(historic_site_validate_blueprint)
    app.register_blueprint(historic_site_show_blueprint)
    app.register_blueprint(login_bp, url_prefix="/auth")
    app.register_blueprint(reset_db_bp)
    app.register_blueprint(csv_export_blueprint)

    # Blueprints nuevos y/o ya actualizados
    app.register_blueprint(historic_site_bp)

    return app