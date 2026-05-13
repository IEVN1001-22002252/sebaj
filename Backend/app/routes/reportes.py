from flask import Blueprint, jsonify, request, send_file
from sqlalchemy.orm import aliased
from app.models import db, Pago, Inscripcion, Beneficiario, Programa, Servicio
from sqlalchemy import func
from datetime import datetime
import pandas as pd
import io

reportes_bp = Blueprint('reportes', __name__)

# --- FUNCIÓN CENTRAL: Lógica compartida para reporte y Excel ---
def procesar_datos_reporte(filtros):
    tipo = filtros.get('tipo_reporte', 'general')
    f_inicio = filtros.get('fecha_inicio')
    f_fin = filtros.get('fecha_fin')       
    prog_alias = aliased(Programa)
    serv_alias = aliased(Servicio)

    query = db.session.query(
        Inscripcion.id_inscripcion,
        Inscripcion.fecha_inscripcion,
        Beneficiario.nombre,
        Beneficiario.apellido_paterno,
        prog_alias.nombre_programa.label('nombre_taller'),
        prog_alias.costo_sesion.label('costo_taller'), 
        serv_alias.nombre_servicio.label('nombre_consulta'),
        serv_alias.costo_sesion.label('costo_consulta')
    ).select_from(Inscripcion)\
     .join(Beneficiario, Inscripcion.id_beneficiario == Beneficiario.id_beneficiario)\
     .outerjoin(prog_alias, Inscripcion.id_programa == prog_alias.id_programa)\
     .outerjoin(serv_alias, Inscripcion.id_servicio == serv_alias.id_servicio)

    if f_inicio:
        query = query.filter(Inscripcion.fecha_inscripcion >= datetime.strptime(f_inicio, '%Y-%m-%d'))
    if f_fin:
        query = query.filter(Inscripcion.fecha_inscripcion <= datetime.strptime(f_fin, '%Y-%m-%d'))
        
    resultados = query.all()
    data_final = []
    
    for r in resultados:
        pagos_relacionados = Pago.query.filter_by(id_inscripcion=r.id_inscripcion).all()
        pagado = sum(float(p.monto_pagado) for p in pagos_relacionados) if pagos_relacionados else 0
        ultimo_metodo = pagos_relacionados[-1].metodo_pago if pagos_relacionados else "N/A"
        
        costo_por_sesion = r.costo_taller if r.nombre_taller else (r.costo_consulta if r.nombre_consulta else 0)
        costo_total = float(costo_por_sesion) * 1
        pendiente = max(0, costo_total - pagado)

        # Filtro lógico
        incluir = (tipo == 'general') or \
                  (tipo == 'talleres' and r.nombre_taller) or \
                  (tipo == 'consultas' and r.nombre_consulta)
            
        if incluir:
            data_final.append({
                "fecha": r.fecha_inscripcion.strftime('%Y-%m-%d') if r.fecha_inscripcion else "N/A",
                "beneficiario": f"{r.nombre} {r.apellido_paterno}",
                "concepto": r.nombre_taller if r.nombre_taller else (r.nombre_consulta if r.nombre_consulta else "N/A"),
                "pagado": float(pagado),
                "pendiente": float(pendiente),
                "metodo": str(ultimo_metodo)
            })
    return data_final

# --- ENDPOINTS ---

@reportes_bp.route('/reportes/generar', methods=['POST'])
def generar_reporte():
    return jsonify(procesar_datos_reporte(request.json))

@reportes_bp.route('/reportes/descargar', methods=['POST'])
def descargar_reporte():
    data = procesar_datos_reporte(request.json)
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')
    output.seek(0)
    
    return send_file(output, download_name="reporte_sebaj.xlsx", as_attachment=True)

@reportes_bp.route('/reportes/estadisticas', methods=['GET'])
def obtener_estadisticas():
    ahora = datetime.utcnow()
    todos = [p for p in Pago.query.all() if p.fecha_pago is not None]
    
    dia = sum(float(p.monto_pagado) for p in todos if p.fecha_pago.date() == ahora.date())
    semana = sum(float(p.monto_pagado) for p in todos 
                 if p.fecha_pago.year == ahora.year and p.fecha_pago.isocalendar()[1] == ahora.isocalendar()[1])
    mes = sum(float(p.monto_pagado) for p in todos 
              if p.fecha_pago.year == ahora.year and p.fecha_pago.month == ahora.month)
    
    return jsonify({
        "dia": float(dia), 
        "semana": float(semana), 
        "mes": float(mes)
    })