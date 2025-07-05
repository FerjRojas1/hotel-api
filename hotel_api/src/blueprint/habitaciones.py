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
# Solo Empleados pueden dar de alta habitaciones
@autenticado('Empleado')
def alta_habitacion():

    try:
        schema = HabitacionDAO()
        data = schema.load(request.json)

        numero_habitacion = data['numero']
        precio_diario = data['precio']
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
            return jsonify({"mensaje": "Niglio bigote"}), 201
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
        # búsqueda
        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion:
            return jsonify({"mensaje": "Habitación no encontrada."}), 404

        # validación y conversión
        data = request.get_json()
        if not isinstance(data, dict) or 'precio' not in data:
            return jsonify({"mensaje": "Se requiere el campo 'precio' en el cuerpo de la solicitud."}), 400

        precio = float(data['precio'])
        if precio <= 0:
            return jsonify({"mensaje": "El precio debe ser un número positivo."}), 400

        # actualización
        habitacion.precio_por_dia = precio  # verificar campo real
        db.session.commit()

        return jsonify({"mensaje": f"Precio de la habitación {habitacion.numero} actualizado a {precio}."}), 200

    except (ValueError, TypeError):
        return jsonify({"mensaje": "El precio debe ser un número decimal válido y positivo."}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/<int:id_habitacion>', methods=['POST'])
# Solo Empleados pueden activar/desactivar habitaciones
@autenticado('Empleado')
def activar_desactivar_habitacion(id_habitacion):

    try:
        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion:
            return jsonify({"mensaje": "Habitación no encontrada."}), 404

        habitacion.activa = not habitacion.activa
        try:
            db.session.commit()
            estado = "activa" if habitacion.activa else "inactiva"
            return jsonify({"mensaje": f"Estado de la habitación {habitacion.numero} cambiado a {estado}."}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al cambiar el estado de la habitación: {str(e)}"}), 500

    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@habitaciones_bp.route('/', methods=['GET'])
# Solo Empleados pueden ver todas las habitaciones (incluyendo inactivas)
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
