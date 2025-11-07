from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, current_app, jsonify, \
    make_response
from flask_jwt_extended import create_access_token, set_access_cookies, get_jwt_identity, jwt_required, \
    unset_jwt_cookies

from app.database.models import PublicUser
from src.web.extensions import oauth


google_login_bp = Blueprint("google_login_controller", __name__, url_prefix="/api")

# ================= LOGIN PÚBLICO (portal) ==============================
@google_login_bp.route("/auth")
def login_jwt():
    google = oauth.create_client("google")
    redirect_uri = url_for("google_login_controller.auth_callback", _external=True, _scheme="http")
    return google.authorize_redirect(redirect_uri)

@google_login_bp.route("/auth/callback")
def auth_callback():
    google = oauth.create_client("google")
    error = request.args.get("error")
    if error is None:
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
            print(f"Redirigiendo a: {frontend_url}")

            response = make_response(redirect(frontend_url))
            set_access_cookies(response, access_token)

            print(f"Headers de respuesta: {response.headers}")
            return response

        except Exception as e:
            print("Error en auth_callback:", e)
            error_url = current_app.config.get("FRONTEND_URL") +"/api/login-error"
            return redirect(error_url)
    else:
        print(f"Error en autenticación con Google: {error}")
        # Redirigir al front con mensaje de error
        frontend_url = current_app.config.get("FRONTEND_URL", "http://localhost:5173")
        return redirect(f"{frontend_url}/login-error?error={error}")

@google_login_bp.get("/user")
@jwt_required()
def get_user():
   current_user = get_jwt_identity()
   user = PublicUser.find_by_id(current_user)
   response = jsonify(user.to_dict())
   return response, 200

@google_login_bp.get('/logout')
@jwt_required( )
def logout_jwt():
  response = jsonify()
  unset_jwt_cookies(response)
  return response, 200