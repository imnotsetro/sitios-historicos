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
from src.web.handlers import error
from app.controllers.auth.login import login_bp
from app.controllers.tag.create import tag_create_blueprint
from app.controllers.historic_site.validate import historic_site_validate_blueprint
from app.controllers.historic_site.show import historic_site_show_blueprint

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    input_filters.register_template_filters(app)
    text_filters.register_template_filters(app)

    init_db(app)

    @app.context_processor
    def inject_user_data():
        logged_in = 'user_id' in session
        first_name_initial = session['first_name'][0] if logged_in else None
        last_name_initial = session['last_name'][0] if logged_in else None

        is_system_admin = False
        if logged_in:
            from app.database.models import User
            user = User.find_by_id(session['user_id'])
            is_system_admin = bool(user and user.is_system_admin)

        return {
            'is_authenticated': logged_in,
            'first_name' : session['first_name'] if logged_in else None,
            'last_name' : session['last_name'] if logged_in else None,
            'initials' : None if not logged_in else (first_name_initial + last_name_initial),
            'email' : session['email'] if 'user_id' in session else None,
            'is_system_admin': is_system_admin,
        }

    @app.before_request
    def require_login():
        # Permitir acceso a recursos estáticos
        if request.endpoint == 'static':
            return None

        # Permitir acceso a rutas exentas
        if request.endpoint in ['loginController.login', 'loginController.logout', 'home', 'setup_db', 'test_db', 'reset_db.reset_db_page', 'reset_db.reset_db', 'feature_flags.list_feature_flags', 'feature_flags.toggle_feature_flag']:
            return None

        # Verificar si el usuario está autenticado
        if 'user_id' not in session:
            abort(401)

        maintenance_mode = feature_flag.get_flag_by_name('admin_maintenance_mode')

        if maintenance_mode and maintenance_mode.is_enabled:
            abort(503, description=feature_flag.get_maintenance_message('admin_maintenance_mode'))

        return None

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    @app.route('/test_db')
    def test_db():
        try:
            u = User.find_by_id(1)
            u2 = User.search_users(email="tem")
            u3 = User.find_by_email("usuario@publico.com")
            a = "pass"
        except Exception as e:
            return jsonify({"error": str(e)}), 500


    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)
    app.register_error_handler(503, error.service_unavailable)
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

    @app.get('/reset_db')
    def reset_db():
        if app.config['ENV'] != 'development':
            return "Reinicio de base de datos solo permitido en entorno de desarrollo.", 403
        try:
            with app.app_context():
                db.drop_all()
                init_db(app)
            return "Base de datos reiniciada y tablas creadas."
        except Exception as e:
            return f"Error al reiniciar la base de datos: {e}", 500

    return app