import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = 60 * 60
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///sms.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret-key-for-sms-tests-32-bytes"
    JWT_SECRET_KEY = "test-jwt-secret-for-sms-tests-32-bytes"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    CORS_ORIGIN = "http://localhost:5173"
