from hotel_api.db import db
from marshmallow import Schema, fields, validate
from datetime import date 
from werkzeug.security import generate_password_hash, check_password_hash 


class Habitacion(db.Model):
    
    __tablename__ = 'habitaciones' 

    _id = db.Column('id_habitacion', db.Integer, primary_key=True)
    _numero = db.Column('numero_habitacion', db.Integer, unique=True, nullable=False) 
    _precio_por_dia = db.Column('precio_diario', db.Float, nullable=False)
    _activa = db.Column('es_activa', db.Boolean, default=True) 

    
    _reservas = db.relationship('Reservation', backref='habitacion', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Habitacion {self._numero} (Activa: {self._activa})>'





class HabitacionDAO(Schema):
   
    id = fields.Integer(dump_only=True, data_key='id')

   
    numero = fields.Integer(required=True, validate=validate.Range(min=1), data_key='numero')

 
    precio = fields.Float(required=True, validate=validate.Range(min=0.01), data_key='precio')


    activa = fields.Boolean(load_default=True, data_key='activa')



    
