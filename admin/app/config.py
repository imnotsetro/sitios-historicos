from datetime import timedelta
from os import environ

from dotenv import dotenv_values

class Config:

    TESTING = False
    JSON_SORT_KEYS = False
    values = dotenv_values('.env')
    SECRET_KEY = values.get('SECRET_KEY') or 'unacontraseñaquedeberiaserseguraperonopuedoaccederalentornodelserverparacambiarla'
    SESSION_TYPE = values.get('SESSION_TYPE') or 'filesystem'

    POSTGRES_HOST = values.get('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = values.get('POSTGRES_PORT', 5432)
    POSTGRES_NAME = values.get('POSTGRES_NAME', 'app_db')
    POSTGRES_USER = values.get('POSTGRES_USER', 'admin')
    POSTGRES_PASSWORD = values.get('POSTGRES_PASSWORD', 'password')

    MINIO_SERVER = values.get('MINIO_SERVER', 'localhost:9000')
    MINIO_ACCESS_KEY = values.get('MINIO_ACCESS_KEY')
    MINIO_SECRET_KEY = values.get('MINIO_SECRET_KEY')
    MINIO_SECURE = values.get('MINIO_SECURE')
    MINIO_BUCKET = values.get('MINIO_BUCKET')

    SQLALCHEMY_DATABASE_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_NAME}"

    GOOGLE_CLIENT_ID = values.get('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = values.get('GOOGLE_CLIENT_SECRET')

    REDIRECT_URI = 'http://localhost:5000/api/auth/callback'
    FRONTEND_URL = 'http://localhost:5173'

    JWT_SECRET_KEY=values.get('JWT_SECRET_KEY')
    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_ACCESS_COOKIE_NAME = "access_token_cookie"
    JWT_ALGORITHM = "HS256"

    # Cookies
    JWT_COOKIE_SECURE = False   # True en producción con HTTPS
    JWT_COOKIE_SAMESITE = "Lax"
    JWT_COOKIE_PATH = "/"

    # CSRF - Si se usa, debe estar en True
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_ACCESS_CSRF_HEADER_NAME = "X-CSRF-TOKEN"

    # Tiempo de expiración (se ajusta según necesidad)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)  # O más tiempo

    # IMPORTANTE: Para que optional=True funcione con tokens expirados
    JWT_DECODE_LEEWAY = 10  # Da 10 segundos de margen

class ProductionConfig(Config):
    ENV = 'production'
    DEBUG = False
    FLASK_DEBUG = 0

    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL", Config.SQLALCHEMY_DATABASE_URI)

    REDIRECT_URI = 'https://admin-grupo04.proyecto2025.linti.unlp.edu.ar/api/auth/callback'
    FRONTEND_URL = 'https://grupo04.proyecto2025.linti.unlp.edu.ar'

    JWT_COOKIE_SECURE = True
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_CSRF_IN_COOKIES = True
    JWT_ACCESS_CSRF_COOKIE_NAME = "csrf_access_token"
    JWT_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
    JWT_COOKIE_SAMESITE = "None"
    JWT_COOKIE_DOMAIN = ".proyecto2025.linti.unlp.edu.ar"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)

class DevelopmentConfig(Config):
    ENV = 'development'
    DEBUG = True
    FLASK_DEBUG = 1

    JWT_COOKIE_DOMAIN = 'localhost'  # Sin puerto

class TestingConfig(Config):
    TESTING = True
    ENV = 'testing'

config = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig,
}