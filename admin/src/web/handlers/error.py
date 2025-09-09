from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPError:
    code: int
    message: str
    description: str

def not_found(e):
    error = HTTPError(code=404,
                      message="Página no encontrada.",
                      description="Lo sentimos, la página que está buscando no existe."
                      )
    return render_template("error.html",error=error), 404

def unauthorized(e):
    error = HTTPError(code=401,
                      message="Unauthorized.",
                      description="Acceso no autorizado."
                      )
    return render_template("error.html",error=error), 401

def internal_server_error(e):
    error = HTTPError(code=500,
                      message="Internal Server Error.",
                      description="Ocurrió un error inesperado."
                      )
    return render_template("error.html",error=error), 500