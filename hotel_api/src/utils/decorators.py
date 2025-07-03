

#args = La lista de categorias que pueden usar la ruta
#Metodo incompleto, falta agregar valiaciones de permisos
from flask import current_app, jsonify
from functools import wraps
from flask import request
import jwt

def autenticado( *cat ):

    def decorador(func_ruta):
        @wraps(func_ruta) 
        def interna(*args,**kwargs):
            secreto = current_app.config["SECRET_KEY"]
            tokenDelHead = request.headers["Authorization"]
            

            try:
                auth = jwt.decode(tokenDelHead.split(" ")[1], secreto, algorithms=["HS256"])
                
                if (cat[0] == auth["categoria"]):
                    return func_ruta(*args,**kwargs)
                

                return {"mensaje": "No autorizado para " + cat[0]},401
            
            except jwt.ExpiredSignatureError:
                return {"mensaje": "Token expirado"}, 401
            except jwt.InvalidTokenError:
                return {"mensaje": "Token inválido"}, 401
            
        
        return interna
    
    return decorador