import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-secreta")

    #mover a variable de entorno
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "postgresql://pepe:1234@hot-db:5432/hotel_db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
