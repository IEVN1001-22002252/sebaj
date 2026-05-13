from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Inscripcion, Programa, Servicio, Pago
from datetime import datetime
import traceback

pagos_bp = Blueprint('pagos', __name__)

@pagos_bp.route('/pendientes/<int:id_beneficiario>/<int:id_area>', methods=['GET'])
def obtener_pendientes(id_beneficiario, id_area):
    try:
        db.session.rollback()
        
        # Definimos los estados que se consideran como "deuda"
        estados_pendientes = ['Inscrito (Sin Pagar)', 'Pago Pendiente']
        
        if int(id_area) == 1: # TALLERES
            pendientes = db.session.query(Inscripcion, Programa)\
                .join(Programa, Inscripcion.id_programa == Programa.id_programa)\
                .filter(Inscripcion.id_beneficiario == id_beneficiario)\
                .filter(Inscripcion.estado.in_(estados_pendientes)).all()
        else: # CONSULTAS
            pendientes = db.session.query(Inscripcion, Servicio)\
                .join(Servicio, Inscripcion.id_servicio == Servicio.id_servicio)\
                .filter(Inscripcion.id_beneficiario == id_beneficiario)\
                .filter(Inscripcion.estado.in_(estados_pendientes)).all()

        data = []
        for ins, maestro in pendientes:
            nombre = maestro.nombre_programa if int(id_area) == 1 else maestro.nombre_servicio
            
            # 1. Sumar lo que ya pagó anteriormente
            total_pagado = db.session.query(db.func.sum(Pago.monto_pagado))\
                             .filter(Pago.id_inscripcion == ins.id_inscripcion).scalar() or 0

            # 2. Calcular el total que debe pagar con descuento
            base = float(ins.pago_inscripcion or 0)
            desc = float(ins.descuento_porcentaje or 0)
            monto_con_descuento = round(base * (1 - (desc / 100)), 2)
            
            # 3. Calcular el saldo restante
            saldo_pendiente = monto_con_descuento - float(total_pagado)

            data.append({
                "id_inscripcion": ins.id_inscripcion,
                "nombre_programa": nombre,
                "monto_base": base,
                "descuento": desc,
                "monto_con_descuento": monto_con_descuento,
                "total_abonado": float(total_pagado),
                "saldo_pendiente": round(saldo_pendiente, 2), # Este es el que usaremos
                "estado": ins.estado
            })

        return jsonify(data), 200

    except Exception as e:
        db.session.rollback()
        print("--- ERROR EN OBTENER PENDIENTES ---")
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@pagos_bp.route('/registrar-cobro', methods=['POST'])
def registrar_cobro():
    try:
        data = request.get_json()
        id_ins = int(data.get('id_inscripcion'))
        monto_recibido = float(data.get('monto_pagado', 0))
        metodo = data.get('metodo_pago', 'Efectivo')
        usuario = data.get('usuario_cobro', 'Admin')

        inscripcion = Inscripcion.query.get(id_ins)
        if not inscripcion:
            return jsonify({"error": "Inscripción no encontrada"}), 404

        # 1. Registrar el abono actual
        nuevo_pago = Pago(
            id_inscripcion=id_ins,
            monto_pagado=monto_recibido,
            metodo_pago=metodo,
            usuario_cobro=usuario,
            fecha_pago=datetime.now()
        )
        db.session.add(nuevo_pago)
        
        # Sincronizamos con la DB para que el SUM incluya el pago que acabamos de añadir
        db.session.flush() 

        # 2. Calcular la suma de TODOS los pagos realizados para esta inscripción
        total_abonado_db = db.session.query(db.func.sum(Pago.monto_pagado))\
                             .filter(Pago.id_inscripcion == id_ins).scalar() or 0
        total_abonado = float(total_abonado_db)

        # 3. Calcular el monto total que DEBERÍA pagar (Costo con descuento)
        base = float(inscripcion.pago_inscripcion or 0)
        desc = float(inscripcion.descuento_porcentaje or 0)
        monto_objetivo = round(base * (1 - (desc / 100)), 2)

        # DEBUG en consola para que verifiques los números
        print(f"--- VERIFICACIÓN DE SALDO ---")
        print(f"Inscripción ID: {id_ins}")
        print(f"Monto Objetivo (Total a pagar): {monto_objetivo}")
        print(f"Total que lleva pagado (acumulado): {total_abonado}")
        print(f"Diferencia: {monto_objetivo - total_abonado}")

        # 4. Comparación lógica
        # Usamos una tolerancia de 0.01 por los decimales
        if total_abonado >= (monto_objetivo - 0.01):
            inscripcion.estado = 'Pagado'
            print("Resultado: Se marca como PAGADO")
        else:
            inscripcion.estado = 'Pago Pendiente'
            print("Resultado: Se marca como PAGO PENDIENTE")

        db.session.commit()
        return jsonify({
            "status": "success",
            "nuevo_estado": inscripcion.estado,
            "total_abonado": total_abonado,
            "monto_objetivo": monto_objetivo
        }), 201

    except Exception as e:
        db.session.rollback()
        print("!!! ERROR EN REGISTRO DE COBRO !!!")
        print(traceback.format_exc()) 
        return jsonify({"error": str(e)}), 500
    
@pagos_bp.route('/beneficiarios-con-deuda', methods=['GET'])
def obtener_beneficiarios_con_deuda():
    try:
        # Definimos los estados que buscamos
        estados_pendientes = ['Inscrito (Sin Pagar)', 'Pago Pendiente']
        
        # Consultamos solo los IDs únicos de beneficiarios con inscripciones pendientes
        deudores = db.session.query(Inscripcion.id_beneficiario)\
            .filter(Inscripcion.estado.in_(estados_pendientes))\
            .distinct().all()
        
        # Convertimos la lista de tuplas [(1,), (5,), (8,)] a una lista simple [1, 5, 8]
        lista_ids = [d[0] for d in deudores]
        
        return jsonify(lista_ids), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500