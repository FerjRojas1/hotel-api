from marshmallow import Schema, fields, validate


class HabitacionDAO(Schema):

    class Meta:
        ordered = True

    id = fields.Integer(dump_only=True, data_key='id')

    numero = fields.Integer(
        required=True, validate=validate.Range(min=1), data_key='numero')

    precio = fields.Float(attribute='precio_por_dia', required=True,
                          validate=validate.Range(min=0.01), data_key='precio')

    activa = fields.Boolean(load_default=True, data_key='activa')
