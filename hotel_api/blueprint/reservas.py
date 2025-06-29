from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from datetime import date, timedelta 
from hotel_api.models.reserva import Reserva
from hotel_api.models.habitacion import Habitacion
from hotel_api.models.usuario import Usuario 
from hotel_api.schemas.reserva_sch import ReservaDAO 
from hotel_api.db import db 
from hotel_api.utils.jwt import jwt_required


reservas_bp = Blueprint('reservas', __name__)

@reservas_bp.route('/', methods=['POST'])
@jwt_required(roles=['Cliente']) 
def alta_reserva():
    
    try:
        schema = ReservaDAO()
        data = schema.load(request.json)

        id_habitacion = data['habitacion']
        fecha_inicio = data['inicio']
        fecha_fin = data['fin']
        id_usuario = request.current_user['user_id'] 

       
        habitacion = Habitacion.query.get(id_habitacion)
        if not habitacion or not habitacion._activa:
            return jsonify({"mensaje": "La habitación no existe o no está activa."}), 404

       
        if fecha_inicio < date.today():
            return jsonify({"mensaje": "La fecha de inicio de la reserva no puede ser en el pasado."}), 400
        
      
        reservations_to_add = []
        current_date = fecha_inicio
        while current_date <= fecha_fin:
           
            existing_reservation = Reserva.query.filter_by(
                _id_habitacion=id_habitacion,
                _fecha_reserva=current_date
            ).first()

            if existing_reservation:
                db.session.rollback() 
                return jsonify({"mensaje": f"La habitación {habitacion._numero} ya está reservada para el {current_date.strftime('%Y-%m-%d')}."}), 409 

          
            new_reservation_day = Reserva(
                _id_habitacion=id_habitacion,
                _id_usuario=id_usuario,
                _fecha_reserva=current_date,
                _estado_pago='Pendiente' 
            )
            reservations_to_add.append(new_reservation_day)
            current_date += timedelta(days=1) 

        
        try:
            db.session.add_all(reservations_to_add)
            db.session.commit()
            return jsonify({"mensaje": f"Reserva(s) creada(s) exitosamente para la habitación {habitacion._numero} del {fecha_inicio} al {fecha_fin}"}), 201
        except IntegrityError: 
            db.session.rollback()
            return jsonify({"mensaje": "Error de integridad: Una o más fechas de la reserva ya están ocupadas."}), 409
        except Exception as e:
            db.session.rollback()
            return jsonify({"mensaje": f"Error al crear la reserva: {str(e)}"}), 500

    except ValidationError as err:
        return jsonify({"mensaje": "Error de validación", "detalles": err.messages}), 400
    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@reservas_bp.route('/', methods=['GET'])
@jwt_required(roles=['Cliente', 'Empleado']) # Tanto clientes como empleados pueden ver las reservas
def listar_reservas():
   
    try:

        reservas = Reserva.query.all()

        habitaciones_dict = {h._id: h._numero for h in Habitacion.query.all()}

        
        reservas_data = []
        for reserva in reservas:
            reserva_dict = {
                "id": reserva._id,
                "numero": habitaciones_dict.get(reserva._id_habitacion, None), 
                "inicio": reserva._fecha_reserva.isoformat(), 
                "fin": reserva._fecha_reserva.isoformat() 
             
            }
            reservas_data.append(reserva_dict)
        
       
        reservas_data.sort(key=lambda x: (x['numero'] if x['numero'] is not None else float('inf'), x['inicio']))

        return jsonify(reservas_data), 200

    except Exception as e:
        return jsonify({"mensaje": "Error al obtener el listado de reservas", "detalles": str(e)}), 500

