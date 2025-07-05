

# args = La lista de categorias que pueden usar la ruta
# Metodo incompleto, falta agregar valiaciones de permisos
from flask import current_app, jsonify
from functools import wraps
from flask import request
import jwt
from .jwt import verificar_token


def autenticado(*cat):

    def decorador(func_ruta):
        @wraps(func_ruta)
        def interna(*args, **kwargs):
            # secreto = current_app.config["SECRET_KEY"]
            # tokenDelHead = request.headers.get("Authorization")
            tokenDelHead = request.headers.get("n-auth")
            if not tokenDelHead:
                return {"mensaje": "No se ha proporcionado un token de autorizacion"}, 401

            if not tokenDelHead.startswith("Bearer ") and not tokenDelHead.startswith("bearer "):
                return {"mensaje": "Formato de token inválido. Se esperaba 'Bearer <token>'"}, 401

            try:
                auth = jwt.decode(tokenDelHead.split(
                    " ")[1], current_app.config["SECRET_KEY"], algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return {"Error": "Token expirado"}
            except jwt.InvalidTokenError:
                return {"Error": "Token inválido"}

            if cat[0].lower() == auth["categoria"].lower():
                request.current_user = {
                    "user_id": auth["id"],
                    "categoria": auth["categoria"]
                }
                return func_ruta(*args, **kwargs)

            return {"mensaje": "No autorizado para " + auth["categoria"]}, 401

        return interna

    return decorador
