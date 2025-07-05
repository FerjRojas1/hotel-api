from flask import Blueprint, request, jsonify 
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from datetime import date, datetime, timedelta 
from hotel_api.src.db import db
from hotel_api.src.models.habitacion import Habitacion
from hotel_api.src.models.reserva import Reserva
from hotel_api.src.schemas.reserva_sch import ReservaDAO
from hotel_api.src.utils.decorators import autenticado 


reservas_bp = Blueprint('reservas', __name__, url_prefix="/reservas")

reserva_dao = ReservaDAO()

@reservas_bp.route('/crear', methods=['POST'])
@autenticado('Cliente') 
def alta_reserva():
    
    try:
       
        schema = ReservaDAO()
        datos_reserva = schema.load(request.get_json())
        
        id_habitacion_solicitada = datos_reserva['habitacion']
        
        
        try:
            fecha_inicio = datetime.strptime(datos_reserva['inicio'], "%d/%m/%Y").date()
            fecha_fin = datetime.strptime(datos_reserva['fin'], "%d/%m/%Y").date()
        except ValueError:
            return jsonify({"mensaje": "Formato de fecha inválido. Use DD/MM/YYYY."}), 400

        id_usuario_autenticado = request.current_user['user_id'] 

        
        if fecha_inicio < date.today():
            return jsonify({"mensaje": "La fecha de inicio de la reserva no puede ser en el pasado."}), 400
        
        if fecha_fin < fecha_inicio:
            return jsonify({"mensaje": "La fecha de fin no puede ser anterior a la fecha de inicio."}), 400

        
        habitacion = Habitacion.query.get(id_habitacion_solicitada)
        if not habitacion or not habitacion.activa:
            return jsonify({"mensaje": f"Habitación con ID {id_habitacion_solicitada} no encontrada o no está activa."}), 404

        
        reserva_solapada_existente = Reserva.query.filter(
            Reserva.id_habitacion == id_habitacion_solicitada,
            Reserva.fecha_inicio <= fecha_fin,
            Reserva.fecha_fin >= fecha_inicio
        ).first()

        if reserva_solapada_existente:
            return jsonify({
                "mensaje": f"La habitación {habitacion.numero} ya está reservada para parte o todo el período solicitado "
                           f"({fecha_inicio.isoformat()} al {fecha_fin.isoformat()})."
            }), 409 

     
        nueva_reserva = Reserva(
            id_habitacion=id_habitacion_solicitada,
            id_usuario=id_usuario_autenticado,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        #    estado_pago='Pendiente' 
        )

        try:
            db.session.add(nueva_reserva)
            db.session.commit()

            return jsonify({
                "mensaje": "Reserva creada exitosamente.",
                "reserva": reserva_dao.dump(nueva_reserva) 
            }), 201 

        except IntegrityError: 
            db.session.rollback()
            return jsonify({"mensaje": "Error de integridad de la base de datos al crear la reserva."}), 409
        except Exception as e:
            db.session.rollback() 
            return jsonify({"mensaje": f"Ocurrió un error inesperado al crear la reserva: {str(e)}"}), 500

    except ValidationError as err:
        return jsonify({"mensaje": "Error de validación", "errores": err.messages}), 400
    except Exception as e:
        return jsonify({"mensaje": "Error interno del servidor", "detalles": str(e)}), 500


@reservas_bp.route('/', methods=['GET'])
@autenticado('Cliente', 'Empleado') 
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
        return jsonify({"mensaje": "Error al obtener el listado de reservas", "detalles": str(e)}), 500







#@reservas_bp.route('/<int:reserva_id>', methods=['DELETE'])
#@autenticado('Empleado')
#def eliminar_reserva(reserva_id):
  
 #   try:
 #       reserva = Reserva.query.get(reserva_id)
 #       if not reserva:
 #           return jsonify({"mensaje": "Reserva no encontrada."}), 404
        
 #       db.session.delete(reserva)
 #       db.session.commit()
 #       return jsonify({"mensaje": "Reserva eliminada exitosamente."}), 200
 #   
 #   except Exception as e:
 #       db.session.rollback()
 #       return jsonify({"mensaje": f"Error al eliminar la reserva: {str(e)}"}), 500

