from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Beneficiario
from datetime import datetime
from sqlalchemy.exc import IntegrityError  # <--- IMPORTANTE: Importar para manejar el error de duplicidad

beneficiarios_bp = Blueprint('beneficiarios', __name__)

@beneficiarios_bp.route('/beneficiarios', methods=['GET'])
def listar_beneficiarios():
    beneficiarios = Beneficiario.query.all()
    data = [{
        "id_beneficiario": b.id_beneficiario,
        "nombre": b.nombre,
        "apellido_paterno": b.apellido_paterno,
        "apellido_materno": b.apellido_materno,
        "curp": b.curp,
        "telefono": b.telefono,
        "correo": b.correo,
        "fecha_registro": b.fecha_registro.strftime('%Y-%m-%d'),
        "estado": b.estado,
        "fecha_nacimiento": b.fecha_nacimiento.strftime('%Y-%m-%d') if b.fecha_nacimiento else None,
        "sexo": b.sexo,
        "direccion": b.direccion,
        "escolaridad": b.escolaridad,
        "grado_estudio": b.grado_estudio,
        "tiene_discapacidad": b.tiene_discapacidad,
        "cual_discapacidad": b.cual_discapacidad,
        "nombre_tutor": b.nombre_tutor,
        "telefono_tutor": b.telefono_tutor,
        "parentesco_tutor": b.parentesco_tutor
    } for b in beneficiarios]
    return jsonify(data), 200

@beneficiarios_bp.route('/beneficiarios/<int:id>', methods=['PUT'])
def actualizar_beneficiario(id):
    data = request.json
    b = Beneficiario.query.get_or_404(id)
    b.nombre = data['nombre']
    b.apellido_paterno = data['apellido_paterno']
    b.apellido_materno = data['apellido_materno']
    b.telefono = data['telefono']
    b.correo = data['correo']
    b.direccion = data['direccion']
    b.estado = data['estado']
    db.session.commit()
    return jsonify({"message": "Actualizado correctamente"}), 200

@beneficiarios_bp.route('/beneficiarios/<int:id>/desactivar', methods=['PATCH'])
def desactivar_beneficiario(id):
    b = Beneficiario.query.get_or_404(id)
    b.estado = 'Inactivo'
    db.session.commit()
    return jsonify({"message": "Beneficiario desactivado"}), 200

@beneficiarios_bp.route('/beneficiarios', methods=['POST'])
def crear_beneficiario():
    data = request.get_json()

    try:
        nuevo = Beneficiario(
            nombre=data['nombre'],
            apellido_paterno=data['apellido_paterno'],
            apellido_materno=data['apellido_materno'],
            curp=data['curp'].strip().upper(),
            fecha_nacimiento=datetime.strptime(data['fecha_nacimiento'], '%Y-%m-%d').date(),
            sexo=data['sexo'],
            telefono=data['telefono'],
            correo=data['correo'],
            direccion=data['direccion'],
            fecha_registro=datetime.now(),
            estado='Activo',
            escolaridad=data.get('escolaridad'),
            grado_estudio=data.get('grado_estudio'),
            tiene_discapacidad=data.get('tiene_discapacidad', 'No'),
            cual_discapacidad=data.get('cual_discapacidad'),
            nombre_tutor=data.get('nombre_tutor'),
            telefono_tutor=data.get('telefono_tutor'),
            parentesco_tutor=data.get('parentesco_tutor')
        )

        db.session.add(nuevo)
        db.session.commit()
        return jsonify({"message": "Beneficiario registrado correctamente"}), 201

    except IntegrityError:
        # Se activa si el CURP ya existe en la base de datos
        db.session.rollback()
        return jsonify({"error": "Esta CURP ya está registrada en el sistema"}), 409
    
    except Exception as e:
        # Manejo de otros errores posibles
        db.session.rollback()
        return jsonify({"error": str(e)}), 400