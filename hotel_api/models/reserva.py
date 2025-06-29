from hotel_api.db import db
from datetime import date 

class Reserva(db.Model):
  
    __tablename__ = 'reservas' 

    
    _id = db.Column(db.Integer, primary_key=True) 
    _id_habitacion = db.Column(db.Integer, db.ForeignKey('habitaciones._id'), nullable=False)
    _id_usuario = db.Column(db.Integer, db.ForeignKey('usuarios._id'), nullable=False)
    _fecha_inicio = db.Column(db.Date, nullable=False) 
    _fecha_fin = db.Column(db.Date, nullable=False)
    _estado_pago = db.Column(db.String(50), default='Pendiente', nullable=False) 

   
    habitacion = db.relationship('Habitacion', backref='reservas_rel', lazy=True)
    usuario = db.relationship('Usuario', backref='reservas_rel', lazy=True)

    def __repr__(self):
    
        return f"<Reserva(id={self._id}, habitacion_id={self._id_habitacion}, " \
               f"usuario_id={self._id_usuario}, inicio={self._fecha_inicio}, " \
               f"fin={self._fecha_fin}, estado_pago={self._estado_pago})>"


class ReservaDAO(Schema):
   
    id = fields.Integer(dump_only=True, data_key='id') 

    idHabitacion = fields.Integer(required=True, validate=validate.Range(min=1), data_key='idHabitacion')
    idUsuario = fields.Integer(required=True, validate=validate.Range(min=1), data_key='idUsuario')

    fechaInicio = fields.Date(required=True, data_key='fechaInicio')
    fechaFin = fields.Date(required=True, data_key='fechaFin')

    estadoPago = fields.String(data_key='estadoPago', load_default='Pendiente',
                               validate=validate.OneOf(["Pendiente", "Pagado", "Cancelado"]))

    @post_load
    def validate_dates(self, data, **kwargs):
        if data['fechaInicio'] > data['fechaFin']:
            raise validate.ValidationError("La fecha de inicio no puede ser posterior a la fecha de fin.", "fechaFin")
        return data