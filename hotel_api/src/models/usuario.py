from db import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
   
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)
    categoria = db.Column(db.String(50), nullable=False) 

    def set_password(self, password):
       
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
       
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
       
        return f"<Usuario(id={self._id}, usuario={self.nombre_usuario}, categoria={self.categoria})>"

    @classmethod
    def find_by_username(cls, username):
       
        return cls.query.filter_by(nombre_usuario=username).first()





