from flask import Flask
from db import db, ma, jwt
from blueprint.auth import auth_bp
from blueprint.busquedas import busquedas_bp
from blueprint.habitaciones import habitaciones_bp
from blueprint.reservas import reservas_bp
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from hotel_api.src.blueprint import reservas

# ver semana 8


def create_app():
    app = Flask(__name__)

    app.config.from_object("config.Config")

    db.init_app(app)
    ma.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(busquedas_bp)
    app.register_blueprint(habitaciones_bp)
    app.register_blueprint(reservas_bp)

    return app
