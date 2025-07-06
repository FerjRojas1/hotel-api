from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from datetime import date
from models.habitacion import Habitacion
from models.reserva import Reserva
from schemas.habitacion_sch import HabitacionDAO
from schemas.reserva_sch import ReservaDAO
from db import db
from utils.decorators import autenticado


habitaciones_bp = Blueprint(
    'habitaciones', __name__, url_prefix="/habitaciones")


@habitaciones_bp.route('/', methods=['POST'])
@autenticado('Empleado')
def alta_habitacion():

    try:
        schema = HabitacionDAO()
        data = schema.load(request.json)

        numero_habitacion = data['numero']
        precio_diario = data['precio_por_dia']
        activa = data.get('activa', True)

        if Habitacion.query.filter_by(numero=numero_habitacion).first():
            return jsonify({"mensaje": "El número de habitación ya existe."}), 409

        nuevo_habitacion = Habitacion(
            numero=numero_habitacion,
            precio_por_dia=precio_diario,
            activa=activa
        )

        try:
            db.session.add(nuevo_habitacion)
            db.session.commit()
            habitacion_schema = HabitacionDAO()
            return jsonify({"mensaje": "Habitacion creada Ok"}), 201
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
@autenticado('Empleado')
def editar_precio_habitacion(id_habitacion):

    try:

        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion:
            return jsonify({"mensaje": "Habitación no encontrada."}), 404

        data = request.get_json()
        if not isinstance(data, dict) or 'precio' not in data:
            return jsonify({"mensaje": "Se requiere el campo 'precio' en el cuerpo de la solicitud."}), 400

        precio = float(data['precio'])
        if precio <= 0:
            return jsonify({"mensaje": "El precio debe ser un número positivo."}), 400

        habitacion.precio_por_dia = precio
        db.session.commit()

        return jsonify({"mensaje": f"Precio de la habitación {habitacion.numero} actualizado a {precio}."}), 200

    except (ValueError, TypeError):
        return jsonify({"mensaje": "El precio debe ser un número decimal válido y positivo."}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>', methods=['DELETE'])
@autenticado('Empleado')
def desactivar_habitacion(id_habitacion):
    habitacion = Habitacion.query.get(id_habitacion)

    if not habitacion:
        return jsonify({"mensaje": f"No se encontró la habitación."}), 404

    if not habitacion.activa:
        return jsonify({"mensaje": f"La habitación ya se encuentra desactivada."}), 400

    try:
        habitacion.activa = False
        db.session.commit()
        return jsonify({"mensaje": f"Habitación fue desactivada exitosamente."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"mensaje": "Error al desactivar la habitación.", "error": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>', methods=['POST'])
@autenticado('Empleado')
def activar_habitacion(id_habitacion):

    habitacion = Habitacion.query.get(id_habitacion)

    if not habitacion:
        return jsonify({"mensaje": f"No se encontró la habitación"}), 404

    if habitacion.activa:
        return jsonify({"mensaje": f"La habitación ya se encuentra activa."}), 400

    try:
        habitacion.activa = True
        db.session.commit()
        return jsonify({"mensaje": f"Habitación activada exitosamente."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"mensaje": "Error al activar la habitación.", "error": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>', methods=['GET'])
@autenticado('Empleado')
def obtener_habitacion(id_habitacion):
    habitacion = Habitacion.query.get(id_habitacion)

    if not habitacion:
        return jsonify({"mensaje": f"No se encontró la habitación con ID {id_habitacion}"}), 404

    try:
        reservas_info = []
        for reserva in habitacion.reservas:
            reservas_info.append({
                "id": reserva.id,
                "inicio": reserva.fecha_inicio.strftime("%Y-%m-%d"),
                "fin": reserva.fecha_fin.strftime("%Y-%m-%d"),
                "usuario": f"{reserva.usuario.nombre_usuario} ({reserva.usuario.id})"
            })

        data = {
            "id": habitacion.id,
            "numero": habitacion.numero,
            "precio": str(habitacion.precio_por_dia),
            "reservas": reservas_info
        }

        return jsonify(data), 200
    except Exception as e:
        return jsonify({"mensaje": "Error al obtener la habitación", "error": str(e)}), 500


@habitaciones_bp.route('/', methods=['GET'])
@autenticado('Empleado')
def ver_todas_habitaciones():

    try:
        habitaciones = Habitacion.query.all()
        habitacion_schema = HabitacionDAO(many=True)
        habitaciones_serializadas = habitacion_schema.dump(habitaciones)

        return {
            "habitaciones": habitaciones_serializadas,
            "cantidad": len(habitaciones_serializadas)
        }, 200

    except Exception as e:
        return jsonify({
            "mensaje": "Error al obtener habitaciones",
            "detalles": str(e)
        }), 500
