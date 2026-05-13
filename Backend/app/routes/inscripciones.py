from flask import Blueprint, request, jsonify
from app.extensions import db
# Importamos Servicio también
from app.models import Inscripcion, Beneficiario, Programa, Servicio , SesionInscripcion
from datetime import datetime

inscripciones_bp = Blueprint('inscripciones', __name__)

@inscripciones_bp.route('/inscripciones', methods=['POST'])
def crear_inscripcion():
    try:
        data = request.get_json()
        
        # 1. Identificamos si es Taller (id_area 1) o Servicio (id_area 2)
        # El frontend debe enviar 'id_area' y el 'id_item'
        id_area = data.get('id_area')
        id_item = data.get('id_item')
        
        # 2. Creamos la instancia mapeando las nuevas columnas
        nueva = Inscripcion(
            id_beneficiario=data['beneficiario_id'],
            numero_sesiones=data['num_sesiones'],
            pago_inscripcion=data['total'], 
            descuento_porcentaje=data['descuento_porcentaje'],
            # Usamos el formato de fecha que viene del front o datetime.now()
            fecha_inscripcion=datetime.strptime(data['fecha_inscripcion'], '%Y-%m-%d'),
            estado='Inscrito (Sin Pagar)', # Valor exacto de tu nuevo Enum
        )

        # 3. Lógica de asignación según el área
        if id_area == 1:
            nueva.id_programa = id_item
            nueva.id_servicio = None
        else:
            nueva.id_servicio = id_item
            nueva.id_programa = None

        db.session.add(nueva)
        db.session.flush()

        fechas = data.get('fechas_sesiones', []) # Recibimos un array de fechas ['2024-03-30', '2024-04-01']
        for f in fechas:
            nueva_sesion = SesionInscripcion(
                id_inscripcion=nueva.id_inscripcion,
                fecha_sesion=datetime.strptime(f, '%Y-%m-%d').date()
            )
            db.session.add(nueva_sesion)

        db.session.commit()
        return jsonify({"message": "Inscripción y sesiones registradas"}), 201
    except Exception as e:
        db.session.rollback()
        import traceback
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@inscripciones_bp.route('/inscripciones', methods=['GET'])
def listar_inscripciones():
    # Usamos Outer Joins porque id_programa o id_servicio pueden ser nulos
    inscripciones = db.session.query(Inscripcion, Beneficiario, Programa, Servicio)\
        .join(Beneficiario, Inscripcion.id_beneficiario == Beneficiario.id_beneficiario)\
        .outerjoin(Programa, Inscripcion.id_programa == Programa.id_programa)\
        .outerjoin(Servicio, Inscripcion.id_servicio == Servicio.id_servicio).all()

    data = []
    for ins, bene, prog, serv in inscripciones:
        # Determinamos el nombre dependiendo de cuál no sea nulo
        nombre_concepto = prog.nombre_programa if prog else (serv.nombre_servicio if serv else "No especificado")
        horario_valor = "Sin horario"
        if prog:
            horario_valor = prog.horario if (prog.horario and prog.horario.strip()) else "Horario de taller"
        elif serv:
            h_serv = getattr(serv, 'horario', None)
            horario_valor = h_serv if (h_serv and h_serv.strip()) else "Cita previa / Consultas"
        data.append({
            "id": ins.id_inscripcion,
            "beneficiario_nombre": f"{bene.nombre} {bene.apellido_paterno}",
            "concepto": nombre_concepto,
            "horario": horario_valor,
            "fecha_inscripcion": ins.fecha_inscripcion.strftime('%Y-%m-%d'),
            "monto": float(ins.pago_inscripcion),
            "estado": ins.estado
        })

    return jsonify(data), 200

@inscripciones_bp.route('/programas', methods=['GET'])
def listar_programas():
    # Esta ruta es la que busca Angular para llenar la lista de Talleres
    programas = Programa.query.all()
    return jsonify([{
        "id_programa": p.id_programa,
        "nombre_programa": p.nombre_programa,
        "costo_sesion": float(p.costo_sesion or 0),
        "horario": p.horario
    } for p in programas]), 200

@inscripciones_bp.route('/servicios', methods=['GET'])
def listar_servicios():
    # ESTA ES LA RUTA QUE TE DABA EL ERROR 404
    servicios = Servicio.query.all()
    return jsonify([{
        "id_servicio": s.id_servicio,
        "nombre_servicio": s.nombre_servicio,
        "costo_sesion": float(s.costo_sesion or 0),
        "horario": s.horario 
    } for s in servicios]), 200