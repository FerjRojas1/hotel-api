from flask import Blueprint, request, jsonify, current_app
from hotel_api.models.usuario import Usuario
from hotel_api.schemas.usuario_sch import UsuarioSch
from hotel_api.db import db, ma
from hotel_api.utils.jwt import generar_token
from marshmallow import ValidationError

auth_bp = Blueprint("auth", __name__)


#CAMBIAR 
@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = UsuarioSch().load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400

    if Usuario.query.filter_by(_email=data["correo"]).first():
        return jsonify({"error": "Correo ya registrado"}), 400

    usuario = Usuario(
        _nombre=data["nombre"],
        _email=data["correo"],
        _rol=data["rol"]
    )
    usuario.set_password(data["password"])
    db.session.add(usuario)
    db.session.commit()
    return jsonify({"mensaje": "Usuario registrado con exito"}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    datos = request.json
    usuario = Usuario.query.filter_by(_email=datos.get("correo")).first()
    if not usuario or not usuario.check_password(datos.get("password")):
        return jsonify({"error": "Credenciales invalidas"}), 401

    token = generar_token(usuario)
    return jsonify({"token": token}), 200



@auth_bp.route("/ok", methods=["GET"])
def ok():
    return {
        "ok":"ok",
    }