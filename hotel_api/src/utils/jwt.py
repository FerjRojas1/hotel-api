import jwt
from datetime import datetime, timedelta
from flask import current_app


def generar_token(usuario):
    payload = {
        "id": usuario.id,
        "nombre": usuario.nombre_usuario,
        "categoria": usuario.categoria,
        "iat": int(datetime.utcnow().timestamp()),
        "exp": datetime.utcnow() + timedelta(hours=8)
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def verificar_token(token):
    try:
        return jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return {"Error": "Token expirado"}
    except jwt.InvalidTokenError:
        return {"Error": "Token inválido"}
