from db import db
from datetime import date 
from hotel_api.src.models.habitacion import Habitacion
from hotel_api.src.models.usuario import Usuario

class Reserva(db.Model):
  
    __tablename__ = 'reservas' 

    
    id = db.Column(db.Integer, primary_key=True) 
    id_habitacion = db.Column(db.Integer, db.ForeignKey('habitaciones.id_habitacion'), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuarios._id'), nullable=False)
    fecha_inicio = db.Column(db.Date, nullable=False) 
    fecha_fin = db.Column(db.Date, nullable=False)
    estado_pago = db.Column(db.String(50), default='Pendiente', nullable=False) 

   
    habitacion = db.relationship('Habitacion', back_populates='reservas')
    usuario = db.relationship('Usuario', backref='reservas_rel', lazy=True)

    def __repr__(self):
    
        return f"<Reserva(id={self.id}, habitacion_id={self.id_habitacion}, " \
               f"usuario_id={self.id_usuario}, inicio={self.fecha_inicio}, " \
               f"fin={self.fecha_fin}, estado_pago={self.estado_pago})>"


