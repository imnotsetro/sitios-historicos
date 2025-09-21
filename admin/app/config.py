from dotenv import dotenv_values

class Config:

    TESTING = False
    JSON_SORT_KEYS = False
    values = dotenv_values('.env')
    SECRET_KEY = values.get('SECRET_KEY')
    SESSION_TYPE = values.get('SESSION_TYPE') or 'filesystem'

    POSTGRES_HOST = values.get('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = values.get('POSTGRES_PORT', 5432)
    POSTGRES_NAME = values.get('POSTGRES_NAME', 'app_db')
    POSTGRES_USER = values.get('POSTGRES_USER', 'admin')
    POSTGRES_PASSWORD = values.get('POSTGRES_PASSWORD', 'password')

    SQLALCHEMY_DATABASE_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_NAME}"

class ProductionConfig(Config):
    ENV = 'production'

    POSTGRES_HOST = 'localhost'
    POSTGRES_PORT = '5432'
    POSTGRES_NAME = 'grupo04'

class DevelopmentConfig(Config):
    DEBUG = True
    ENV = 'development'

class TestingConfig(Config):
    TESTING = True
    ENV = 'testing'

config = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig,
}