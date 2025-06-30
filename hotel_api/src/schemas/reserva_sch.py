from marshmallow import Schema, fields, validate, post_load, ValidationError
from datetime import date 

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