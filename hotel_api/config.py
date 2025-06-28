import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-secreta")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/hotel_db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
