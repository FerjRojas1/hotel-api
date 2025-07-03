from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from datetime import date, datetime, timedelta 
from hotel_api.src.db import db
from hotel_api.src.models.habitacion import Habitacion
from hotel_api.src.models.reserva import Reserva
from hotel_api.src.schemas.reserva_sch import ReservaDAO
from hotel_api.src.utils.jwt import jwt_required

reservas_bp = Blueprint('reservas', __name__)

reserva_dao = ReservaDAO()

@reservas_bp.route('/', methods=['POST'])
@jwt_required(roles=['Cliente']) # Solo clientes pueden realizar reservas
def alta_reserva():
    
    try:
        schema = ReservaDAO()
        data = schema.load(request.json)

        id_habitacion_solicitada = data['habitacion']
        fecha_inicio = data['inicio']
        fecha_fin = data['fin']
        id_usuario_autenticado = request.current_user['user_id'] 

        
        habitacion = Habitacion.query.get(id_habitacion_solicitada)
        if not habitacion or not habitacion.activa:
            return jsonify({"mensaje": "La habitación no existe o no está activa."}), 404

       
        if fecha_inicio < date.today():
            return jsonify({"mensaje": "La fecha de inicio de la reserva no puede ser en el pasado."}), 400
        
       
        reservations_to_add = []
        current_date = fecha_inicio
        while current_date <= fecha_fin:

            existing_reservation = Reserva.query.filter(
                Reserva.id_habitacion == id_habitacion_solicitada,
                Reserva.fecha_inicio <= current_date,
                Reserva.fecha_fin >= current_date
            ).first()

            if existing_reservation:
                db.session.rollback()
                return jsonify({"mensaje": f"La habitación {habitacion.numero} ya está reservada para el {current_date.strftime('%Y-%m-%d')}."}), 409

         
            new_reservation_day = Reserva(
                id_habitacion=id_habitacion_solicitada,
                id_usuario=id_usuario_autenticado,
                fecha_inicio=current_date,
                fecha_fin=current_date,   
                estado_pago='Pendiente' 
            )
            reservations_to_add.append(new_reservation_day)
            current_date += timedelta(days=1)


        try:
            db.session.add_all(reservations_to_add)
            db.session.commit()
            return jsonify({"mensaje": f"Reserva(s) creada(s) exitosamente para la habitación {habitacion.numero} del {fecha_inicio} al {fecha_fin}"}), 201
        except IntegrityError:
            db.session.rollback()
            return jsonify({"mensaje": "Error de integridad: Una o más fechas de la reserva ya están ocupadas."}), 409
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al crear la reserva: {str(e)}"}), 500

    except ValidationError as err:
        
        response_data = {"mensaje": "Error de validación", "detalles": err.messages}
        return (jsonify(response_data), 400)
    except Exception as e:
       
        db.session.rollback()
        response_data = {"mensaje": "Error interno del servidor", "detalles": str(e)}
        return (jsonify(response_data), 500)
          

@reservas_bp.route('/', methods=['GET'])
@jwt_required(roles=['Cliente', 'Empleado'])
def listar_reservas():
   
    try:
        reservas = Reserva.query.all()

        habitaciones_dict = {h.id: h.numero for h in Habitacion.query.all()}

        reservas_data = []
        for reserva in reservas:
            reserva_dict = {
                "id": reserva.id,
                "numero": habitaciones_dict.get(reserva.id_habitacion, None),
                "inicio": reserva.fecha_inicio.isoformat(),
                "fin": reserva.fecha_fin.isoformat()
            }
            reservas_data.append(reserva_dict)
        
        reservas_data.sort(key=lambda x: (x['numero'] if x['numero'] is not None else float('inf'), x['inicio']))

        return jsonify(reservas_data), 200

    except Exception as e:
        response_data = {"mensaje": "Error al obtener el listado de reservas", "detalles": str(e)}
        return (jsonify(response_data), 500)
