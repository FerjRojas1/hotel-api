from flask import Flask
from hotel_api.db import db, ma
from hotel_api.blueprint.auth import auth_bp
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow

#ver semana 8


def create_app():
    app = Flask(__name__)
    
    app.config.from_object("hotel_api.config.Config")
    
    db.init_app(app)
    ma.init_app(app)

    app.register_blueprint(auth_bp)

    return app
