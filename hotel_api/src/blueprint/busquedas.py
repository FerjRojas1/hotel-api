from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from datetime import date, timedelta 
from models.habitacion import Habitacion
from models.reserva import Reserva
from schemas.habitacion_sch import HabitacionDAO
from schemas.reserva_sch import ReservaDAO 
from db import db 


busquedas_bp = Blueprint('busquedas', __name__, url_prefix="/habitaciones")

# @busquedas_bp.route('/habitaciones/disponibles', methods=['GET'])
# # @jwt_required(roles=['Cliente']) 
# def buscar_habitaciones_disponibles():
    
#     inicio_fecha_str = request.args.get('inicio_fecha')
#     fin_fecha_str = request.args.get('fin_fecha')

#     if not inicio_fecha_str or not fin_fecha_str:
#         return jsonify({"mensaje": "Se requieren 'inicio_fecha' y 'fin_fecha' como parámetros de consulta."}), 400
    
#     try:
#         inicio_fecha = date.fromisoformat(inicio_fecha_str)
#         fin_fecha = date.fromisoformat(fin_fecha_str)
#     except ValueError:
#         return jsonify({"mensaje": "Formato de fecha inválido. Use AAAA-MM-DD."}), 400

#     if inicio_fecha > fin_fecha:
#         return jsonify({"mensaje": "La fecha de inicio no puede ser posterior a la fecha de fin."}), 400
#     if inicio_fecha < date.today():
#         return jsonify({"mensaje": "Las fechas de búsqueda no pueden ser en el pasado."}), 400

   
#     all_active_rooms = Habitacion.query.filter_by(_activa=True).all()
#     available_rooms = []

#     for habitacion in all_active_rooms:
#         is_room_available = True
#         current_date = inicio_fecha
#         while current_date <= fin_fecha:
#             existing_reservation = Reserva.query.filter_by(
#                 _id_habitacion=habitacion._id,
#                 _fecha_reserva=current_date
#             ).first()
#             if existing_reservation:
#                 is_room_available = False
#                 break
#             current_date += timedelta(days=1)

#         if is_room_available:
#             available_rooms.append(habitacion)
    
#     habitacion_schema = HabitacionDAO(many=True)
#     return jsonify(habitacion_schema.dump(available_rooms)), 200


# @busquedas_bp.route('/habitaciones/por_dia', methods=['GET'])
# # @jwt_required(roles=['Cliente']) 
# def buscar_habitaciones_por_dia():
    
#     fecha_str = request.args.get('fecha')

#     if not fecha_str:
#         return jsonify({"mensaje": "Se requiere 'fecha' como parámetro de consulta."}), 400
    
#     try:
#         target_date = date.fromisoformat(fecha_str)
#     except ValueError:
#         return jsonify({"mensaje": "Formato de fecha inválido. Use AAAA-MM-DD."}), 400
    
#     if target_date < date.today():
#         return jsonify({"mensaje": "La fecha de búsqueda no puede ser en el pasado."}), 400

    
#     all_active_rooms = Habitacion.query.filter_by(_activa=True).all()
    
#     occupied_room_ids = [
#         res._id_habitacion for res in Reserva.query.filter_by(_fecha_reserva=target_date).all()
#     ]

#     available_rooms_data = []
#     occupied_rooms_data = []

#     habitacion_schema = HabitacionDAO()

#     for habitacion in all_active_rooms:
#         if habitacion._id in occupied_room_ids:
#             occupied_rooms_data.append(habitacion_schema.dump(habitacion))
#         else:
#             available_rooms_data.append(habitacion_schema.dump(habitacion))
    
#     return jsonify({
#         "available_rooms": available_rooms_data,
#         "occupied_rooms": occupied_rooms_data
#     }), 200


@busquedas_bp.route('/filtrar', methods=['GET'])
# @jwt_required(roles=['Cliente']) 
def buscar_habitaciones_precio_menor_que():

    precio_max_str = request.args.get('precio')
    if not precio_max_str:
        return {"mensaje": "Se requiere 'precio' como parámetro."}, 400
    
    try:
        precio_max = float(precio_max_str)
        if precio_max <= 0:
            return {"mensaje": "El precio máximo debe ser un número positivo."}, 400
    except ValueError:
        return {"mensaje": "El precio máximo debe ser un número."}, 400

    habitaciones = Habitacion.query.filter(
        Habitacion.precio_por_dia < precio_max, 
        Habitacion.activa == True
    ).all()
    habitacion_schema = HabitacionDAO(many=True)

    return habitacion_schema.dump(habitaciones), 200


# @busquedas_bp.route('/habitaciones/<int:id_habitacion>', methods=['GET'])
# # @jwt_required(roles=['Empleado'])
# def obtener_detalles_habitacion(id_habitacion):
    
#     habitacion = Habitacion.query.get(id_habitacion)
#     if not habitacion:
#         return jsonify({"mensaje": "Habitación no encontrada."}), 404
    
  
#     today = date.today()
  
#     reservas_futuras = [
#         reserva for reserva in habitacion.reservas_habitacion if reserva._fecha_reserva >= today
#     ]

  
#     habitacion_dao = HabitacionDAO()
#     reserva_dao = ReservaDAO(many=True) 

#     habitacion_data = habitacion_dao.dump(habitacion)
  
#     habitacion_data['reservas'] = reserva_dao.dump(reservas_futuras)
    
#     return jsonify(habitacion_data), 200

