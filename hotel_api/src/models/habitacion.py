from db import db
from marshmallow import Schema, fields, validate
from datetime import date 
from werkzeug.security import generate_password_hash, check_password_hash 
from hotel_api.src.models.habitacion import Habitacion
from hotel_api.src.models.usuario import Usuario


class Habitacion(db.Model):
    
    __tablename__ = 'habitaciones' 

    id = db.Column('id_habitacion', db.Integer, primary_key=True)
    numero = db.Column('numero_habitacion', db.Integer, unique=True, nullable=False) 
    precio_por_dia = db.Column('precio_diario', db.Float, nullable=False)
    activa = db.Column('es_activa', db.Boolean, default=True) 

    
    reservas = db.relationship('Reserva', back_populates='habitacion', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Habitacion {self._numero} (Activa: {self._activa})>'









    
