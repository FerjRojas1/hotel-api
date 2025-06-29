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





