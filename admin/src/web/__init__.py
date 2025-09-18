from flask import Flask, render_template, flash, redirect, url_for
from datetime import datetime
from app.config import config
from app.template_filters import input_filters, text_filters
from app.forms.user.register import RegisterForm
from src.web.handlers import error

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

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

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

    return app