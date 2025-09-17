import os
from dotenv import dotenv_values

class Config:

    TESTING = False
    values = dotenv_values('.env')
    SECRET_KEY = values.get('SECRET_KEY')
    SESSION_TYPE = values.get('SESSION_TYPE') or 'filesystem'

class ProductionConfig(Config):
    ENV = 'production'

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