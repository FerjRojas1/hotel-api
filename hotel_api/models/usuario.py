from hotel_api.db import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
   
    __tablename__ = 'usuarios'

    _id = db.Column(db.Integer, primary_key=True)
    _nombre_usuario = db.Column(db.String(120), unique=True, nullable=False)
    _password_hash = db.Column(db.String(128), nullable=False)
    _categoria = db.Column(db.String(50), nullable=False) 

    def set_password(self, password):
       
        self._password_hash = generate_password_hash(password)

    def check_password(self, password):
       
        return check_password_hash(self._password_hash, password)

    def __repr__(self):
       
        return f"<Usuario(id={self._id}, usuario={self._nombre_usuario}, categoria={self._categoria})>"

    @classmethod
    def find_by_username(cls, username):
       
        return cls.query.filter_by(_nombre_usuario=username).first()


from marshmallow import Schema, fields, validate, ValidationError, post_load


class UsuarioDAO(Schema):
   
    id = fields.Integer(dump_only=True, data_key='id')

   
    usuario = fields.String(required=True, data_key='usuario',
                            validate=validate.Length(min=3))

   
    clave = fields.String(required=True, load_only=True, data_key='clave',
                          validate=validate.Length(min=6)) 

    clave1 = fields.String(required=False, load_only=True, data_key='clave1',
                           validate=validate.Length(min=6))
    clave2 = fields.String(required=False, load_only=True, data_key='clave2',
                           validate=validate.Length(min=6))

   
    categoria = fields.String(required=True, data_key='categoria',
                              validate=validate.OneOf(["Cliente", "Empleado"]))

   
    @post_load
    def validate_password_match(self, data, **kwargs):
        if 'clave1' in data and 'clave2' in data: 
            if data['clave1'] != data['clave2']:
                raise ValidationError("Las claves no coinciden.", "clave2")
            
            data['clave'] = data['clave1'] 
        return data

    