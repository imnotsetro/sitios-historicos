from flask import current_app, request, redirect, make_response, session
from flask_jwt_extended import create_access_token, set_access_cookies

from app.controllers.api.auth import api_auth_bp
from app.database.models import PublicUser
from src.web.extensions import oauth


@api_auth_bp.get("/callback")
def callback():
    google = oauth.create_client("google")
    error = request.args.get("error")

    if error is not None:
        print(f"Error en autenticación con Google: {error}")
        # Redirigir al front con mensaje de error
        frontend_url = current_app.config.get("FRONTEND_URL", "http://localhost:5173")
        return redirect(f"{frontend_url}/login-error?error={error}")

    try:
        google.authorize_access_token()
        user_info = google.get("https://openidconnect.googleapis.com/v1/userinfo").json()
        user = PublicUser.find_by_email(user_info.get('email'))
        if user is None:
            user = PublicUser.create(user_info.get('name'), user_info.get('email'),user_info.get('picture'))
        else:
            user.update(user_info.get('name'), user_info.get('email'), user_info.get('picture'))

        # Creacion de JWT cookie
        access_token = create_access_token(identity=str(user.id))
        print(f"Token creado: {access_token[:20]}...")

        frontend_url = current_app.config.get("FRONTEND_URL", "http://localhost:5173")
        nextUrl = session.pop("next", None)

        response = make_response(redirect(nextUrl if nextUrl else frontend_url))
        set_access_cookies(response, access_token)

        return response

    except Exception as e:
        error_url = current_app.config.get("FRONTEND_URL") +"/api/login-error"
        print("Error en auth_callback:", e)
        return redirect(error_url)