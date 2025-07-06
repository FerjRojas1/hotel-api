from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from datetime import date, timedelta
from models.habitacion import Habitacion
from models.reserva import Reserva
from schemas.habitacion_sch import HabitacionDAO
from schemas.reserva_sch import ReservaDAO
from db import db
from datetime import datetime
from utils.decorators import autenticado


busquedas_bp = Blueprint('busquedas', __name__, url_prefix="/habitaciones")


@busquedas_bp.route('/diario', methods=['GET'])
#en la consigna dice Cliente, pero manda el programa, es para Empleado
@autenticado('Empleado')
def buscar_habitaciones_por_dia():

    fecha_str = request.args.get('fecha')

    if not fecha_str:
        return {"mensaje": "Se requiere 'fecha' como parámetro."}, 400

    try:
        # target_date = date.fromisoformat(fecha_str)
        fecha_obj = datetime.strptime(fecha_str, "%d/%m/%Y").date()

    except ValueError:
        return {"mensaje": "Formato de fecha inválido. Use DD/MM/YYYY."}, 400

    activas = Habitacion.query.filter_by(activa=True).all()

    ocupadas_ids = [
        res.id_habitacion
        for res in Reserva.query
        .filter(Reserva.fecha_inicio <= fecha_obj, Reserva.fecha_fin >= fecha_obj)
        .all()
    ]

    habitacion_schema = HabitacionDAO()

    habitaciones = []
    for habitacion in activas:
        estado = "libre"
        if habitacion.id in ocupadas_ids:
            estado = "ocupada"

        habitaciones.append({
            "numero": habitacion.numero,
            "estado": estado
        })

    return {
        "cantidad": activas.__len__(),
        "habitaciones": habitaciones
    }, 200


@busquedas_bp.route('/filtrar', methods=['GET'])
@autenticado('Cliente')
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


@busquedas_bp.route('/disponibles', methods=['GET'])
@autenticado('Cliente')
def buscar_habitaciones_disponibles():

    inicio_fecha_str = request.args.get('inicio')
    fin_fecha_str = request.args.get('fin')

    if not inicio_fecha_str or not fin_fecha_str:
        return {"mensaje": "Se requieren 'inicio' y 'fin' como parámetros."}, 400

    try:
        inicio_fecha = datetime.strptime(inicio_fecha_str, "%d/%m/%Y").date()
        fin_fecha = datetime.strptime(fin_fecha_str, "%d/%m/%Y").date()
    except ValueError:
        return {"mensaje": "Formato de fecha inválido. Use DD/MM/YYYY."}, 400

    if inicio_fecha > fin_fecha:
        return {"mensaje": "La fecha de inicio no puede ser posterior a la fecha de fin."}, 400
    if inicio_fecha < date.today():
        return {"mensaje": "La fecha de inicio no puede ser anterior a hoy."}, 400

    activas = Habitacion.query.filter_by(activa=True).all()
    disponibles = []

    for habitacion in activas:
        esta_disponible = True

        fecha = inicio_fecha
        while fecha <= fin_fecha:
            existe_reserva = Reserva.query.filter_by(
                id_habitacion=habitacion.id,
                fecha_inicio=fecha
            ).first()

            if existe_reserva:
                esta_disponible = False
                break

            fecha += timedelta(days=1)

        if esta_disponible:
            disponibles.append(habitacion)

    habitacion_schema = HabitacionDAO(
        only=('id', 'numero', 'precio'), many=True)
    return habitacion_schema.dump(disponibles), 200


# @busquedas_bp.route('/<int:id>', methods=['GET'])
# @autenticado('Empleado')
# def obtener_detalles_habitacion(id):

#     habitacion = Habitacion.query.get(id)
#     if not habitacion:
#         return {"mensaje": "Habitación no encontrada."}, 404

#     hoy = date.today()

#     reservas_futuras = [
#         reserva for reserva in habitacion.reservas if reserva.fecha_fin and reserva.fecha_fin >= hoy
#     ]

#     habitacion_dao = HabitacionDAO()
#     reserva_dao = ReservaDAO(many=True)

#     habitacion_data = habitacion_dao.dump(habitacion)

#     habitacion_data['reservas'] = reserva_dao.dump(reservas_futuras)

#     return habitacion_data, 200
