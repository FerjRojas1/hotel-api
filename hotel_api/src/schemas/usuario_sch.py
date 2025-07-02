from marshmallow import Schema, fields, validate, post_load, ValidationError 


class UsuarioRegistroDAO(Schema):
  
    id = fields.Integer(dump_only=True, data_key='id')

   
    usuario = fields.String(required=True, data_key='usuario',
                            validate=validate.Length(min=3))

    
    clave1 = fields.String(required=True, load_only=True, data_key='clave1',
                           validate=validate.Length(min=6))
    clave2 = fields.String(required=True, load_only=True, data_key='clave2',
                           validate=validate.Length(min=6))

    categoria = fields.String(required=True, data_key='categoria',
                              validate=validate.OneOf(["Cliente", "Empleado"]))

    @post_load
    def validate_password_match(self, data, **kwargs):
      
        if data['clave1'] != data['clave2']:
            raise ValidationError("Las claves no coinciden.", "clave2")
        return data

class UsuarioLoginDAO(Schema):

    
    usuario = fields.String(required=True, data_key='usuario',
                            validate=validate.Length(min=3))

    clave = fields.String(required=True, load_only=True, data_key='clave',
                          validate=validate.Length(min=6))

    