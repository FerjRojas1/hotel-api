from marshmallow import Schema, fields, validate, post_load, ValidationError
from datetime import date


class ReservaDAO(Schema):

    id = fields.Integer(dump_only=True, data_key='id')

    habitacion = fields.Integer(required=True, validate=validate.Range(min=1))
    inicio = fields.Date(required=True, format="%d/%m/%Y")
    fin = fields.Date(required=True, format="%d/%m/%Y")

    @post_load
    def validate_dates(self, data, **kwargs):
        if data['inicio'] > data['fin']:
            raise ValidationError(
                "La fecha de inicio no puede ser posterior a la fecha de fin.",
                field_name="fin"
            )
        return data
