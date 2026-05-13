from flask import Blueprint, jsonify
from app.models import Programa, Servicio # Importamos ambos modelos

programas_bp = Blueprint('programas', __name__)

@programas_bp.route('/programas', methods=['GET'])
def listar_programas():
    try:
        programas = Programa.query.all()
        servicios = Servicio.query.all()
        
        data = []
        
        # Mapeo de Talleres (ID Área 1)
        for p in programas:
            data.append({
                "id_item": p.id_programa,
                "nombre": p.nombre_programa,
                "costo": float(p.costo_sesion),
                "id_area": 1,
                "horario": p.horario if hasattr(p, 'horario') else 'No definido'
            })
            
        # Mapeo de Consultas (ID Área 2)
        for s in servicios:
            data.append({
                "id_item": s.id_servicio,
                "nombre": s.nombre_servicio,
                "costo": float(s.costo_sesion),
                "id_area": 2,
                "horario": 'Previa cita'
            })
            
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500