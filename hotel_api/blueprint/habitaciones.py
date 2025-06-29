from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError 
from datetime import date 
from hotel_api.models.habitacion import Habitacion
from hotel_api.models.reserva import Reserva 
from hotel_api.schemas.habitacion_sch import HabitacionDAO
from hotel_api.schemas.reserva_sch import ReservaDAO 
from hotel_api.db import db 
from hotel_api.utils.jwt import jwt_required


habitaciones_bp = Blueprint('habitaciones', __name__)

@habitaciones_bp.route('/', methods=['POST'])
@jwt_required(roles=['Empleado']) # Solo Empleados pueden dar de alta habitaciones
def alta_habitacion():
   
    try:
        schema = HabitacionDAO()
        data = schema.load(request.json)

        numero_habitacion = data['numero']
        precio_diario = data['precio']
        activa = data.get('activa', True)

        
        if Habitacion.query.filter_by(_numero=numero_habitacion).first():
            return jsonify({"mensaje": "El número de habitación ya existe."}), 409 

        new_room = Habitacion(
            _numero=numero_habitacion,
            _precio_por_dia=precio_diario,
            _activa=activa
        )

        try:
            db.session.add(new_room)
            db.session.commit()
            habitacion_schema = HabitacionDAO()
            return jsonify(habitacion_schema.dump(new_room)), 201
        except IntegrityError:
            db.session.rollback()
            return jsonify({"mensaje": "Error de integridad: El número de habitación ya existe."}), 409
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al crear la habitación: {str(e)}"}), 500

    except ValidationError as err:
        return jsonify({"mensaje": "Error de validación", "detalles": err.messages}), 400
    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>/precio', methods=['PUT'])
@jwt_required(roles=['Empleado']) # Solo Empleados pueden editar el precio
def editar_precio_habitacion(id_habitacion):
    
    try:
        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion:
            return jsonify({"mensaje": "Habitación no encontrada."}), 404

        data = request.json
        if not data or 'precio' not in data:
            return jsonify({"mensaje": "Se requiere el campo 'precio' en el cuerpo de la solicitud."}), 400

        try:
            precio = float(data['precio'])
            if precio <= 0:
                raise ValueError("El precio debe ser un número positivo.")
        except (ValueError, TypeError):
            return jsonify({"mensaje": "El precio debe ser un número decimal válido y positivo."}), 400

        
        habitacion._precio_por_dia = precio
        try:
            db.session.commit()
            return jsonify({"mensaje": f"Precio de la habitación {habitacion._numero} actualizado a {precio}."}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al editar el precio: {str(e)}"}), 500

    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>', methods=['POST'])
@jwt_required(roles=['Empleado']) # Solo Empleados pueden activar/desactivar habitaciones
def activar_desactivar_habitacion(id_habitacion):
    
    try:
        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion:
            return jsonify({"mensaje": "Habitación no encontrada."}), 404

        
        habitacion._activa = not habitacion._activa
        try:
            db.session.commit()
            estado = "activa" if habitacion._activa else "inactiva"
            return jsonify({"mensaje": f"Estado de la habitación {habitacion._numero} cambiado a {estado}."}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al cambiar el estado de la habitación: {str(e)}"}), 500

    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/', methods=['GET'])
@jwt_required(roles=['Empleado']) # Solo Empleados pueden ver todas las habitaciones (incluyendo inactivas)
def ver_todas_habitaciones():
   
    try:
        habitaciones = Habitacion.query.all()
        habitacion_schema = HabitacionDAO(many=True)
        return jsonify(habitacion_schema.dump(habitaciones)), 200
    except Exception as e:
        return jsonify({"mensaje": "Error al obtener habitaciones", "detalles": str(e)}), 500

