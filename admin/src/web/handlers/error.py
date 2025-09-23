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
    error = HTTPError(
        code=404,
        message="Página no encontrada",
        description="La página que intentas acceder no existe o ha sido movida a otra ubicación.",
        suggestion="Verifica la URL o utiliza el menú de navegación para encontrar lo que buscas.",
        icon="fas fa-search",
        severity="warning"
    )
    return render_template("error.html", error=error), 404

def unauthorized(e):
    error = HTTPError(
        code=401,
        message="Acceso no autorizado",
        description="No tienes los permisos necesarios para acceder a este recurso. Es posible que necesites iniciar sesión.",
        suggestion="Inicia sesión con una cuenta válida o contacta al administrador si crees que deberías tener acceso.",
        icon="fas fa-lock",
        severity="warning"
    )
    return render_template("error.html", error=error), 401

def forbidden(e):
    error = HTTPError(
        code=403,
        message="Acceso prohibido",
        description="Tu cuenta no tiene los privilegios suficientes para realizar esta acción o acceder a este contenido.",
        suggestion="Contacta al administrador del sistema para solicitar los permisos necesarios.",
        icon="fas fa-ban",
        severity="error"
    )
    return render_template("error.html", error=error), 403

def method_not_allowed(e):
    error = HTTPError(
        code=405,
        message="Método no permitido",
        description="El método HTTP utilizado no está permitido para este recurso.",
        suggestion="Verifica que estés utilizando el método correcto (GET, POST, etc.) para esta operación.",
        icon="fas fa-times-circle",
        severity="error"
    )
    return render_template("error.html", error=error), 405

def internal_server_error(e):
    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description="Ocurrió un problema inesperado en el servidor. Nuestro equipo técnico ha sido notificado automáticamente.",
        suggestion="Intenta nuevamente en unos minutos. Si el problema persiste, contacta al soporte técnico.",
        icon="fas fa-exclamation-triangle",
        severity="error"
    )
    return render_template("error.html", error=error), 500

def bad_gateway(e):
    error = HTTPError(
        code=502,
        message="Puerta de enlace incorrecta",
        description="El servidor recibió una respuesta inválida del servidor upstream.",
        suggestion="Este es un problema temporal. Intenta recargar la página en unos momentos.",
        icon="fas fa-server",
        severity="error"
    )
    return render_template("error.html", error=error), 502

def service_unavailable(e):
    error = HTTPError(
        code=503,
        message="Servicio no disponible",
        description="El servidor está temporalmente fuera de servicio debido a mantenimiento o sobrecarga.",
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