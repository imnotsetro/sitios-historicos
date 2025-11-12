from flask import url_for, current_app

from app.controllers.api.auth import api_auth_bp
from src.web.extensions import oauth


@api_auth_bp.get('/login')
def login():
    scheme = "http" if current_app.config.get("ENV") == "development" else "https"

    google = oauth.create_client("google")
    redirect_uri = url_for(
        "api_auth.callback",
        _external=True,
        _scheme=scheme
    )

    return google.authorize_redirect(redirect_uri)