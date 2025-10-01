from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPError:
    code: int
    message: str
    description: str
    suggestion: str
    icon: str
    severity: str  # 'warning', 'error', 'info'

def not_found(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "La página que intentas acceder no existe o ha sido movida a otra ubicación."

    error = HTTPError(
        code=404,
        message="Página no encontrada",
        description=description,
        suggestion="Verifica la URL o utiliza el menú de navegación para encontrar lo que buscas.",
        icon="fas fa-search",
        severity="warning"
    )
    return render_template("error.html", error=error), 404

def unauthorized(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "No tienes los permisos necesarios para acceder a este recurso. Es posible que necesites iniciar sesión."

    error = HTTPError(
        code=401,
        message="Acceso no autorizado",
        description=description,
        suggestion="Inicia sesión con una cuenta válida o contacta al administrador si crees que deberías tener acceso.",
        icon="fas fa-lock",
        severity="warning"
    )
    return render_template("error.html", error=error), 401

def forbidden(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "Tu cuenta no tiene los privilegios suficientes para realizar esta acción o acceder a este contenido."

    error = HTTPError(
        code=403,
        message="Acceso prohibido",
        description=description,
        suggestion="Contacta al administrador del sistema para solicitar los permisos necesarios.",
        icon="fas fa-ban",
        severity="error"
    )
    return render_template("error.html", error=error), 403

def method_not_allowed(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "El método HTTP utilizado no está permitido para este recurso."

    error = HTTPError(
        code=405,
        message="Método no permitido",
        description=description,
        suggestion="Verifica que estés utilizando el método correcto (GET, POST, etc.) para esta operación.",
        icon="fas fa-times-circle",
        severity="error"
    )
    return render_template("error.html", error=error), 405

def internal_server_error(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "Ocurrió un problema inesperado en el servidor. Nuestro equipo técnico ha sido notificado automáticamente."

    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description=description,
        suggestion="Intenta nuevamente en unos minutos. Si el problema persiste, contacta al soporte técnico.",
        icon="fas fa-exclamation-triangle",
        severity="error"
    )
    return render_template("error.html", error=error), 500

def bad_gateway(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "El servidor recibió una respuesta inválida del servidor upstream."

    error = HTTPError(
        code=502,
        message="Puerta de enlace incorrecta",
        description=description,
        suggestion="Este es un problema temporal. Intenta recargar la página en unos momentos.",
        icon="fas fa-server",
        severity="error"
    )
    return render_template("error.html", error=error), 502

def service_unavailable(e):
    custom_description = getattr(e, 'description', None)
    if custom_description and custom_description != type(e).description:
        description = custom_description
    else:
        description = "El servidor está temporalmente fuera de servicio debido a mantenimiento o sobrecarga."

    error = HTTPError(
        code=503,
        message="Servicio no disponible",
        description=description,
        suggestion="El servicio se restablecerá pronto. Intenta acceder nuevamente en unos minutos.",
        icon="fas fa-tools",
        severity="warning"
    )
    return render_template("error.html", error=error), 503

# Función auxiliar para registrar todos los manejadores
def register_error_handlers(app):
    app.register_error_handler(401, unauthorized)
    app.register_error_handler(403, forbidden)
    app.register_error_handler(404, not_found)
    app.register_error_handler(405, method_not_allowed)
    app.register_error_handler(500, internal_server_error)
    app.register_error_handler(502, bad_gateway)
    app.register_error_handler(503, service_unavailable)