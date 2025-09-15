from flask import Flask, render_template, flash, redirect, url_for
from datetime import datetime
from app.config import config
from src.web.handlers import error
from app.forms.test_form import UserForm
from app.template_filters import input_filters, text_filters

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    @app.route('/user', methods=['GET', 'POST'])
    def user_form():
        form = UserForm()

        if form.validate_on_submit():
            # Procesar los datos del formulario
            username = form.username.data
            email = form.email.data
            # ... resto de campos

            flash('Usuario creado exitosamente', 'success')
            return redirect(url_for('user_form'))

        return render_template('user_form.html', form=form)

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    return app