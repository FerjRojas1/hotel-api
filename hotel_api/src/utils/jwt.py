import jwt
from datetime import datetime, timedelta
from flask import current_app

def generar_token(usuario):
    payload = {

        #CAMBIAR PARA QUE COINCIDA CON LA CONSIGNA
        "sub": usuario._id,
        "nombre": usuario._nombre,
        "rol": usuario._rol,
        "exp": datetime.utcnow() + timedelta(hours=8)
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")

def verificar_token(token):
    try:
        return jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
