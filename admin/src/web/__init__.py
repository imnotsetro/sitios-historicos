from authlib.integrations.flask_client import OAuth
from flask import Flask, render_template, redirect, url_for, request, abort, session
from datetime import datetime

from flask_session import Session

from app.config import config
from app.controllers.database.reset_db import reset_db_bp
from app.database.database import init_db, db
from app.database.models import User
from app.database.models import FeatureFlag as feature_flag
from app.template_filters import input_filters, text_filters
from app.controllers.admin.feature_flags import feature_flags_blueprint
from app.controllers.user import user_bp
from app.controllers.historic_site import historic_site_bp
from src.web.handlers import error
from app.controllers.auth.login import login_bp
from src.web.handlers.error import register_error_handlers
from src.web.handlers.error import register_error_handlers
from app.controllers.tag import tag_bp
from app.services.minio.storage import storage
from src.web.extensions import oauth
from flask_cors import CORS
from flask_jwt_extended import JWTManager

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    input_filters.register_template_filters(app)
    text_filters.register_template_filters(app)

    register_error_handlers(app)

    init_db(app)
    storage.init_app(app)
    app.config["JWT_SECRET_KEY"] = app.config.get("SECRET_KEY")
    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    app.config["JWT_ALGORITHM"] = "HS256"
    app.config["JWT_COOKIE_SECURE"] = env == "production"
    app.config["JWT_COOKIE_SAMESITE"] = "Lax"  # o "None" si el front está en otro dominio
    app.config["JWT_COOKIE_PATH"] = "/"
    app.config["JWT_COOKIE_CSRF_PROTECT"] = False  # solo para desarrollo
    app.config['JWT_COOKIE_DOMAIN'] = 'localhost'  # Sin puerto
    jwt = JWTManager(app)

    s = Session()
    s.init_app(app)

    # Permitir CORS con envío de cookies
    CORS(app, supports_credentials=True, origins=["http://localhost:5173"])

    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=app.config["GOOGLE_CLIENT_ID"],
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={"scope": "openid email profile"},
    )

    @app.context_processor
    def inject_user_data():
        logged_in = 'user_id' in session
        first_name_initial = session['first_name'][0] if logged_in else None
        last_name_initial = session['last_name'][0] if logged_in else None

        is_system_admin = False
        user = None
        if logged_in:
            try:
                from app.database.models import User
                from flask import current_app

                # Verificar que db esté inicializada con esta app
                if hasattr(current_app, 'extensions') and 'sqlalchemy' in current_app.extensions:
                    user = User.find_by_id(session['user_id'])
                    is_system_admin = bool(user and user.is_system_admin)
            except RuntimeError:
                # Si hay error de contexto de app o db no inicializada, simplemente ignorar
                pass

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
            # Permitir acceso a rutas exentas, que no requieren login (públicas o parte del flujo OAuth)
            public_endpoints = [
                'loginController.login',
                'loginController.logout',
                'google_login_controller.api.auth',
                'google_login_controller.api.callback',
                'google_login_controller.api.get_user'
            ]
            if request.endpoint in public_endpoints:
                return None
            # Otras rutas, a casa pete
            else:
                abort(404)

        user = User.find_by_id(session['user_id'])

        # Si no existe el usuario o no está activo, a casa pete
        if not user or not user.is_active:
            session.clear()
            abort(401)

        maintenance_mode = feature_flag.get_flag_by_name('admin_maintenance_mode')

        if maintenance_mode and maintenance_mode.is_enabled \
        and request.endpoint not in ['feature_flags.list_feature_flags', 'feature_flags.toggle_feature_flag', 'loginController.logout']:
            if not user.is_system_admin:
                session.clear()
                abort(503, description=maintenance_mode.maintenance_message or "El sistema está en mantenimiento.")
            else:
                return redirect(url_for('feature_flags.list_feature_flags'))

        # Si ya inició sesión, su cuenta está activa y quiere acceder al login,
        # o es medio marmota o quiere hacer cosas que no debe. Al home directo.
        if request.endpoint == 'loginController.login':
            return redirect(url_for('home'))

        if request.endpoint in ['loginController.logout', 'user.profile']:
            return None

        # Si no tiene permisos, a casa pete.
        if not user.has_permission(request.endpoint.replace(".", "_")):
            abort(403)

        return None

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    app.register_blueprint(feature_flags_blueprint)
    app.register_blueprint(login_bp)
    app.register_blueprint(reset_db_bp)

    # Blueprints nuevos y/o ya actualizados
    app.register_blueprint(historic_site_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(tag_bp)
    from app.controllers.auth.google_login import google_login_bp
    app.register_blueprint(google_login_bp)

    return app