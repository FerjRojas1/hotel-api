from marshmallow import Schema, fields, validate, validates, ValidationError

class UsuarioSch(Schema):

    
    #CAMBIAR PARA QUE COINCIDA CON LA CONSIGNA
    nombre = fields.String(required=True, data_key="nombre")
    email = fields.Email(required=True, data_key="correo")
    password = fields.String(required=True, validate=validate.Length(min=6), load_only=True)
    rol = fields.String(required=True, validate=validate.OneOf(["Cliente", "Empleado"]))
