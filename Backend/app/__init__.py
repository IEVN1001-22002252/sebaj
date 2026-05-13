from flask import Flask, app
from flask_cors import CORS
from config import config
from app.extensions import db
from app.routes.programas import programas_bp
from app.routes.inscripciones import inscripciones_bp
from app.routes.beneficiarios import beneficiarios_bp
from flask_jwt_extended import JWTManager, get_jwt, jwt_required
from functools import wraps
from app.routes.auth import auth_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(config['development'])
    app.config["JWT_SECRET_KEY"] = "tu_clave_secreta_super_segura" # Cámbiala en producción
    jwt = JWTManager(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": "http://localhost:4200"}}
    )

    db.init_app(app)

    from app.routes.beneficiarios import beneficiarios_bp
    app.register_blueprint(beneficiarios_bp, url_prefix="/api")

    from app.routes.inscripciones import inscripciones_bp
    app.register_blueprint(inscripciones_bp, url_prefix='/api')

    app.register_blueprint(programas_bp, url_prefix='/api')

    from app.routes.pagos import pagos_bp
    app.register_blueprint(pagos_bp, url_prefix='/api')

    from app.routes.reportes import reportes_bp
    app.register_blueprint(reportes_bp, url_prefix='/api')

    app.register_blueprint(auth_bp, url_prefix='/api')


    @app.route("/test")
    def test():
        return {"message": "API OK"}

    return app