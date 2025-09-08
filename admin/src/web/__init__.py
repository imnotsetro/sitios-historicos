from flask import Flask
from flask import render_template
from datetime import datetime

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    @app.route('/')
    def home():
        return render_template('home.html', current_year=datetime.now().year)

    return app