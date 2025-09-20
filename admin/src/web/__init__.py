from flask import Flask, render_template
from datetime import datetime
from app.config import config
from app.template_filters import input_filters, text_filters
from app.controllers.tag.list import tag_list_blueprint
from app.controllers.user.create import user_create_blueprint
from src.web.handlers import error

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
    app.register_blueprint(user_create_blueprint)
    app.register_blueprint(tag_list_blueprint)

    return app