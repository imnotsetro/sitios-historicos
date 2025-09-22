from flask import Flask, render_template, flash, redirect, url_for, jsonify, request, session
from datetime import datetime

from sqlalchemy import select

from app.config import config
from app.database.database import init_db, db
from app.database.models import User
from app.template_filters import input_filters, text_filters
from app.forms.user.register import RegisterForm
from src.web.handlers import error
from app.controllers.auth.login import login_bp

# BD simulada para validacion de emails
# ELIMINAR LUEGO DE IMPLEMENTAR LA VERIFICACION
# DE EMAILS EN LA BD REAL
users = [
    {"email": "test@example.com"},
    {"email": "user@correo.com"}
]

# BD simulada para mostrar tags
tags_Example = [
    {"name": "Museo Nacional", "slug":"museo-nacional"},
    {"name": "Estadio De Futbol", "slug":"estadio-de-futbol"},
    {"name": "Restaurante", "slug":"restaurante"},
]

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
            'is_authenticated': 'user_id' in session,
            'first_name' : session['first_name'] if 'user_id' in session else None,
            'last_name' : session['last_name'] if 'user_id' in session else None,
            'initials' : first_name_initial + last_name_initial,
            'email' : session['email'] if 'user_id' in session else None,
        }

    @app.before_request
    def require_login():
        # Permitir acceso a rutas exentas
        if request.endpoint in ['login']:
            return None

        # Verificar si el usuario está autenticado
        #if 'user_id' not in session:
        #    return redirect(url_for('login'))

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

    with app.app_context():
        try:
           init_db(app)
           print("✅ Conexión a PostgreSQL exitosa")
        except Exception as e:
            print(f"❌ Error de conexión a PostgreSQL: {e}")

    @app.route('/register', methods=['GET', 'POST'])

    def register():
        form = RegisterForm()
        if form.validate_on_submit():
            email = form.email.data.strip().lower()
            # VERIFICA SI EL EMAIL DEL USUARIO YA EXISTE EN LA BD
            if any(u["email"] == email for u in users):
                flash('Un usuario ya fue creado con ese email.', 'danger')
            else:
                # EL USUARIO NO SE GUARDA EN LA BD!
                # EN ESTA LINEA DEBE GUARDARSE EL USUARIO EN LA BD
                flash('Usuario creado correctamente.', 'success')
                return redirect(url_for('register'))
        return render_template('register_form.html', form=form)

    @app.route('/tags', methods=['GET', 'POST'])
    def tags():
        return render_template('index_tags.html', tags=tags_Example)

    @app.route('/login')
    def login():
        return render_template('login.html')

    app.register_blueprint(login_bp, url_prefix="/auth")

    return app