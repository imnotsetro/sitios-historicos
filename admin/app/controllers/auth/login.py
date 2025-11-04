from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, current_app, jsonify

from app.database.models import feature_flag, PublicUser
from app.database.models.user import User
from app.forms.auth.login import LoginForm
from src.web.extensions import oauth

login_bp = Blueprint("loginController", __name__, url_prefix="/auth")

# Ruta para login
@login_bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = User.find_by_email(email)
        correcto = usuario.check_password(form.password.data) if usuario else False

        if not correcto:
            form.email.errors.append("Credenciales incorrectas.")
            return render_template("login.html", form=form)

        if not usuario.is_active:
            abort(403,"Tu cuenta se encuentra temporalmente bloqueada. Por favor, contactá al administrador para resolver el problema.")

        maintenance_mode = feature_flag.FeatureFlag.get_flag_by_name('admin_maintenance_mode')

        mantenimiento = maintenance_mode and maintenance_mode.is_enabled
        if mantenimiento and not usuario.is_system_admin:
            abort(503, description=maintenance_mode.maintenance_message)

        session["user_id"] = usuario.id
        session['first_name'] = usuario.first_name
        session['last_name'] = usuario.last_name
        session['email'] = usuario.email

        if mantenimiento and usuario.is_system_admin:
            return redirect(url_for("feature_flags.list_feature_flags"))

        return redirect("/")

        return redirect("/")

    return render_template("login.html", form=form)


# ---- Ruta para logout COMPARTIDA (logout tanto para front como para back) ---
@login_bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    # Si lo llama el front (fetch POST)
    if request.method == "POST" or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"message": "logged_out"}), 200
    else:
        # Si fue una visita directa (GET desde navegador)
        return redirect(url_for("loginController.login"))
    #return redirect(url_for("loginController.login"))

# ================= LOGIN PÚBLICO (portal) ==============================
@login_bp.route("/google")
def login_google():
    google = oauth.create_client("google")
    redirect_uri = url_for("loginController.auth_callback", _external=True, _scheme="http")
    return google.authorize_redirect(redirect_uri)

@login_bp.route("/callback")
def auth_callback():
    google = oauth.create_client("google")
    try:
        token = google.authorize_access_token()
        user_info = google.get("https://openidconnect.googleapis.com/v1/userinfo").json()
        user = PublicUser.find_by_email(user_info.get('email'))
        if user is None:
            user = PublicUser.create(user_info.get('name'), user_info.get('email'),user_info.get('picture'))
        else:
            user.update(user_info.get('name'), user_info.get('email'), user_info.get('picture'))
        session["user"] = user_info
        frontend_url = current_app.config.get("FRONTEND_URL", "http://localhost:5173")
        return redirect(frontend_url)
    except Exception as e:
        print("Error en auth_callback:", e)
        error_url = current_app.config.get("FRONTEND_URL") +"/auth/login-error"
        return redirect(error_url)

# --- RUTA PÚBLICA ---
@login_bp.route("/user", methods=["GET"])
def get_user():
    """Devuelve info del usuario PUBLICO logueado o error si no hay sesión"""
    user = session.get("user")
    if user:
        return jsonify(user)
    else:
        return jsonify({"error": "not_logged_in"}), 401


