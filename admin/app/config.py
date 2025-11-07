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

    REDIRECT_URI = 'http://localhost:5000/auth/callback'
    FRONTEND_URL = 'http://localhost:5173'

    JWT_SECRET_KEY=values.get('JWT_SECRET_KEY')
    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_ACCESS_COOKIE_NAME="jwt_access_token"

    JWT_ALGORITHM = "HS256"
    JWT_COOKIE_SECURE = False  # True si usás HTTPS
    JWT_COOKIE_SAMESITE = "Lax"  # o "None" si el front está en otro dominio

    JWT_COOKIE_CSRF_PROTECT = False  # solo para desarrollo


class ProductionConfig(Config):
    ENV = 'production'
    DEBUG = False
    FLASK_DEBUG = 0

    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL", Config.SQLALCHEMY_DATABASE_URI)

    REDIRECT_URI = 'https://grupo04.proyecto2025.linti.unlp.edu.ar/login/callback'
    FRONTEND_URL = 'https://grupo04.proyecto2025.linti.unlp.edu.ar'
    JWT_ACCESS_COOKIE_PATH = FRONTEND_URL+"/api/auth"

class DevelopmentConfig(Config):
    ENV = 'development'
    DEBUG = True
    FLASK_DEBUG = 1
    JWT_ACCESS_COOKIE_PATH = "http://localhost:5000/api/auth"

class TestingConfig(Config):
    TESTING = True
    ENV = 'testing'
    JWT_ACCESS_COOKIE_PATH = "http://localhost:5000/api/auth"

config = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig,
}