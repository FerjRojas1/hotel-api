from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from models.usuario import Usuario
from db import db
from utils import jwt
# from werkzeug.security import generate_password_hash, check_password_hash


from schemas.usuario_sch import UsuarioRegistroDAO, UsuarioLoginDAO

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/registro', methods=['POST'])
def register():

    try:
        schema = UsuarioRegistroDAO()
        data = schema.load(request.json)

        username = data['usuario']
        password = data['clave1']
        category = data['categoria']

        if Usuario.query.filter_by(nombre_usuario=username).first():
            return jsonify({"mensaje": "El nombre de usuario ya existe."}), 409

        new_user = Usuario(nombre_usuario=username, categoria=category)
        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()
            return jsonify({"mensaje": "Usuario registrado exitosamente."}), 201
        except IntegrityError:
            db.session.rollback()
            return jsonify({"mensaje": "Error de integridad: El nombre de usuario ya existe."}), 409
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al registrar usuario: {str(e)}"}), 500

    except ValidationError as err:
        return jsonify({"mensaje": "Error de validación", "detalles": err.messages}), 400
    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():

    try:
        schema = UsuarioLoginDAO(only=('usuario', 'clave'))
        data = schema.load(request.json)

        username = data['usuario']
        password = data['clave']

        user = Usuario.query.filter_by(nombre_usuario=username).first()

        if user and user.check_password(password):

            access_token = jwt.generar_token(user)
            return jsonify({
                "token": access_token,
                "categoria": user.categoria
            }), 200
        else:
            return jsonify({"mensaje": "Credenciales inválidas"}), 401

    except ValidationError as err:
        return jsonify({"mensaje": "Error de validación", "detalles": err.messages}), 400
    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


# @auth_bp.route("/reiniciar", methods=["GET"])
# def prueba():

#     db.drop_all()
#     db.create_all()
#     return {
#         "mensaje":"base de datos reconstruida",
#     }


@auth_bp.route("/", methods=["GET"])
def raiz():

    return {
        "mensaje":"Consultar documentacion_api.pdf",
    }
