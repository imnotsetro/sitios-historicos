from flask import Flask, render_template, flash, redirect, url_for, jsonify, request, session
from datetime import datetime

from admin.app.config import config
from admin.app.database.database import init_db, db
from admin.app.database.models import User
from admin.app.template_filters import input_filters, text_filters
from admin.app.controllers.tag.list import tag_list_blueprint
from admin.app.controllers.user.create import user_create_blueprint
from admin.src.web.handlers import error
from admin.app.controllers.auth.login import login_bp

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    input_filters.register_template_filters(app)
    text_filters.register_template_filters(app)

    @app.context_processor
    def inject_user_data():
        logged_in = 'user_id' in session
        first_name_initial = session['first_name'][0] if logged_in else None
        last_name_initial = session['last_name'][0] if logged_in else None

        return {
            'is_authenticated': logged_in,
            'first_name' : session['first_name'] if logged_in else None,
            'last_name' : session['last_name'] if logged_in else None,
            'initials' : None if not logged_in else (first_name_initial + last_name_initial),
            'email' : session['email'] if 'user_id' in session else None,
        }

    @app.before_request
    def require_login():
        # Permitir acceso a recursos estáticos
        if request.endpoint == 'static':
            return None

        # Permitir acceso a rutas exentas
        if request.endpoint in ['loginController.login', 'home']:
            return None

        # Verificar si el usuario está autenticado
        if 'user_id' not in session:
            return redirect(url_for('loginController.login'))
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
    app.register_blueprint(user_create_blueprint)
    app.register_blueprint(tag_list_blueprint)

    with app.app_context():
        try:
           init_db(app)
           print("✅ Conexión a PostgreSQL exitosa")
        except Exception as e:
            print(f"❌ Error de conexión a PostgreSQL: {e}")

    app.register_blueprint(login_bp, url_prefix="/auth")

    return app