import datetime
import decimal
from datetime import timezone

from app.extensions import db


class Area(db.Model):
    __tablename__ = 'area'

    id_area = db.Column(db.Integer, primary_key=True)
    nombre_area = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.String(150), nullable=False)

    programas = db.relationship('Programa', backref='area', lazy=True)
    servicios = db.relationship('Servicio', backref='area', lazy=True)


class Beneficiario(db.Model):
    __tablename__ = 'beneficiario'

    id_beneficiario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    apellido_paterno = db.Column(db.String(50), nullable=False)
    apellido_materno = db.Column(db.String(50), nullable=False)

    curp = db.Column(db.String(18), unique=True, nullable=False)

    fecha_nacimiento = db.Column(db.Date, nullable=False)

    sexo = db.Column(
        db.Enum('Masculino', 'Femenino', 'Otro'),
        nullable=False
    )

    telefono = db.Column(db.String(15), nullable=False)
    correo = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(150), nullable=False)
    escolaridad = db.Column(db.String(100))
    grado_estudio = db.Column(db.String(50))
    tiene_discapacidad = db.Column(db.Enum('Sí', 'No'), default='No')
    cual_discapacidad = db.Column(db.String(200))
    nombre_tutor = db.Column(db.String(150))
    telefono_tutor = db.Column(db.String(15))
    parentesco_tutor = db.Column(db.String(100))

    fecha_registro = db.Column(db.DateTime, nullable=False, default=datetime.datetime.utcnow)

    estado = db.Column(
        db.Enum('Activo', 'Inactivo'),
        nullable=False
    )

    consultas = db.relationship('Consulta', backref='beneficiario', lazy=True)
    inscripciones = db.relationship('Inscripcion', backref='beneficiario', lazy=True)


class Rol(db.Model):
    __tablename__ = 'rol'

    id_rol = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(30), nullable=False)
    descripcion = db.Column(db.String(100), nullable=False)

    usuarios = db.relationship('Usuario', backref='rol', lazy=True)


class Programa(db.Model):
    __tablename__ = 'talleres'

    id_programa = db.Column(db.Integer, primary_key=True)
    nombre_programa = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.String(150), nullable=False)
    horario = db.Column(db.String(50), nullable=False)

    costo_sesion = db.Column(db.Numeric(8, 2), nullable=False)

    fecha_inicio = db.Column(db.Date, nullable=False)
    fecha_fin = db.Column(db.Date, nullable=False)

    estado = db.Column(
        db.Enum('Activo', 'Finalizado', 'Cancelado'),
        nullable=False
    )

    id_area = db.Column(
        db.Integer,
        db.ForeignKey('area.id_area'),
        nullable=False
    )

    inscripciones = db.relationship('Inscripcion', backref='programa', lazy=True)


class Servicio(db.Model):
    __tablename__ = 'consultas'

    id_servicio = db.Column(db.Integer, primary_key=True)
    nombre_servicio = db.Column(db.String(50), nullable=False)
    horario = db.Column(db.String(50), nullable=True)

    costo_sesion = db.Column(db.Numeric(8, 2), nullable=False)
    descripcion = db.Column(db.String(150), nullable=False)

    id_area = db.Column(
        db.Integer,
        db.ForeignKey('area.id_area'),
        nullable=False
    )

    consultas = db.relationship('Consulta', backref='servicio', lazy=True)


class Usuario(db.Model):
    __tablename__ = 'usuario'

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(50), nullable=False)

    correo = db.Column(db.String(100), unique=True, nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)

    estado = db.Column(
        db.Enum('Activo', 'Inactivo'),
        nullable=False
    )

    id_rol = db.Column(
        db.Integer,
        db.ForeignKey('rol.id_rol'),
        nullable=False
    )


class Consulta(db.Model):
    __tablename__ = 'consulta'

    id_consulta = db.Column(db.Integer, primary_key=True)

    fecha_consulta = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.datetime.utcnow
    )

    observaciones = db.Column(db.Text, nullable=False)

    id_beneficiario = db.Column(
        db.Integer,
        db.ForeignKey('beneficiario.id_beneficiario'),
        nullable=False
    )

    id_servicio = db.Column(
        db.Integer,
        db.ForeignKey('consultas.id_servicio'),
        nullable=False
    )


class Inscripcion(db.Model):
    __tablename__ = 'inscripcion'

    id_inscripcion = db.Column(db.Integer, primary_key=True)

    id_programa = db.Column(
        db.Integer,
        db.ForeignKey('talleres.id_programa'),
        nullable=True
    )
    id_servicio = db.Column(
        db.Integer, 
        db.ForeignKey('consultas.id_servicio'), 
        nullable=True
    )
    descuento_porcentaje = db.Column(db.Numeric(5, 2), nullable=False)
    pago_inscripcion = db.Column(db.Numeric(8, 2), nullable=False)

    numero_sesiones = db.Column(db.Integer, nullable=False)

    fecha_inscripcion = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    estado = db.Column(
        db.Enum('Inscrito (Sin Pagar)', 'Pagado', 'Pago Pendiente'), 
        default='Inscrito (Sin Pagar)',
        nullable=False
    )

    id_beneficiario = db.Column(
        db.Integer,
        db.ForeignKey('beneficiario.id_beneficiario'),
        nullable=False
    )
    sesiones = db.relationship('SesionInscripcion', backref='inscripcion', lazy=True)

class Pago(db.Model):
    __tablename__ = 'pagos'
    id_pago = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey('inscripcion.id_inscripcion'), nullable=False)
    monto_pagado = db.Column(db.Float, nullable=False)
    fecha_pago = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc)) # Fecha real de entrada a caja
    metodo_pago = db.Column(db.String(50), default='Efectivo')
    usuario_cobro = db.Column(db.String(50), default='Admin') # Quién recibió el dinero
    metodo_pago = db.Column(db.Enum('Efectivo', 'Tarjeta'), default='Efectivo')

class SesionInscripcion(db.Model):
    __tablename__ = 'sesiones_inscripcion'
    id_sesion = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey('inscripcion.id_inscripcion'))
    fecha_sesion = db.Column(db.Date, nullable=False)
    asistencia = db.Column(db.String(20), default='Pendiente')