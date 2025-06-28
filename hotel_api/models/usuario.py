from hotel_api.db import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):

    
        #CAMBIAR PARA QUE COINCIDA CON LA CONSIGNA
    __tablename__ = "usuarios"
    
    _id = db.Column("id", db.Integer, primary_key=True)
    _nombre = db.Column("nombre", db.String(100), nullable=False)
    _email = db.Column("email", db.String(100), unique=True, nullable=False)
    _password_hash = db.Column("password", db.String(128), nullable=False)
    _rol = db.Column("rol", db.String(20), nullable=False)  # 'Cliente' o 'Empleado'
    
    def set_password(self, password):
        self._password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self._password_hash, password)
