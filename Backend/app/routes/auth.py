from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash
from app.models import Usuario # Importa tu modelo

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    correo = data.get('correo')
    password = data.get('contrasena')

    usuario = Usuario.query.filter_by(correo=correo).first()

    # OJO: Si tus contraseñas NO están hasheadas en BD, usa: if usuario and usuario.contrasena == password:
    # Si YA usas hasheo (recomendado), usa check_password_hash:
    if usuario and check_password_hash(usuario.contrasena, password):
        
        # Creamos el token con el rol como "claim" adicional
        access_token = create_access_token(
            identity=str(usuario.id_usuario),
            additional_claims={"rol": usuario.rol.nombre_rol}
        )
        return jsonify({
            "access_token": access_token,
            "rol": usuario.rol.nombre_rol,
            "nombre": usuario.nombre_usuario
        }), 200

    return jsonify({"msg": "Credenciales inválidas"}), 401
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get("rol") == "admin":
            return fn(*args, **kwargs)
        else:
            return jsonify({"msg": "Acceso denegado: Requiere rol de administrador"}), 403
    return wrapper