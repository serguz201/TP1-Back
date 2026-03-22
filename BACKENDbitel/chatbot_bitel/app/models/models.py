# app/models/models.py
"""
Modelos SQLAlchemy — mapean 1:1 con las entidades del Modelo ER.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    Boolean, Float, Enum, DECIMAL, ForeignKey, SmallInteger
)
from sqlalchemy.orm import relationship
from config.database import Base
import enum


# ── Enums ──────────────────────────────────────────────────────────────

class EstadoUsuario(str, enum.Enum):
    activo = "activo"
    inactivo = "inactivo"
    suspendido = "suspendido"

class CanalConversacion(str, enum.Enum):
    web = "web"
    app = "app"

class EstadoConversacion(str, enum.Enum):
    activa = "activa"
    resuelta = "resuelta"
    escalada = "escalada"

class RolMensaje(str, enum.Enum):
    user = "user"
    bot = "bot"

class TipoServicio(str, enum.Enum):
    consulta_saldo = "consulta_saldo"
    cambio_plan = "cambio_plan"
    activar_servicio = "activar_servicio"
    portabilidad = "portabilidad"
    bloqueo_linea = "bloqueo_linea"

class EstadoSolicitud(str, enum.Enum):
    pendiente = "pendiente"
    en_proceso = "en_proceso"
    resuelta = "resuelta"
    cancelada = "cancelada"

class PrioridadQueja(str, enum.Enum):
    alta = "alta"
    media = "media"
    baja = "baja"

class MetodoPago(str, enum.Enum):
    yape = "yape"
    plin = "plin"
    tarjeta = "tarjeta"
    agente = "agente"
    banca_movil = "banca_movil"

class EstadoPago(str, enum.Enum):
    pendiente = "pendiente"
    completado = "completado"
    fallido = "fallido"
    reembolsado = "reembolsado"


# ── Modelos ────────────────────────────────────────────────────────────

class PlanServicio(Base):
    __tablename__ = "plan_servicio"

    id_plan        = Column(Integer, primary_key=True, autoincrement=True)
    nombre_plan    = Column(String(80), nullable=False)
    descripcion    = Column(Text)
    precio_mensual = Column(DECIMAL(10, 2), nullable=False)
    gb_datos       = Column(DECIMAL(6, 2))
    min_llamadas   = Column(Integer)
    sms_incluidos  = Column(Integer)
    vigencia_dias  = Column(Integer, default=30)
    activo         = Column(Boolean, default=True)

    usuarios = relationship("Usuario", back_populates="plan")
    pagos    = relationship("Pago", back_populates="plan")


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario      = Column(Integer, primary_key=True, autoincrement=True)
    numero_telefono = Column(String(15), unique=True, nullable=False)
    email           = Column(String(120), unique=True)
    nombre          = Column(String(80), nullable=False)
    apellido        = Column(String(80))
    dni             = Column(String(12))
    password_hash   = Column(String(256), nullable=False)
    fecha_registro  = Column(DateTime, default=datetime.utcnow)
    estado          = Column(Enum(EstadoUsuario), default=EstadoUsuario.activo)
    id_plan         = Column(Integer, ForeignKey("plan_servicio.id_plan"))

    plan           = relationship("PlanServicio", back_populates="usuarios")
    sesiones       = relationship("Sesion", back_populates="usuario")
    conversaciones = relationship("Conversacion", back_populates="usuario")
    pagos          = relationship("Pago", back_populates="usuario")
    quejas         = relationship("QuejaReclamo", back_populates="usuario")
    feedbacks      = relationship("Feedback", back_populates="usuario")


class Sesion(Base):
    __tablename__ = "sesion"

    id_sesion        = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario       = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    token            = Column(String(512), nullable=False)
    fecha_inicio     = Column(DateTime, default=datetime.utcnow)
    fecha_expiracion = Column(DateTime, nullable=False)
    ip_origen        = Column(String(45))
    activa           = Column(Boolean, default=True)

    usuario = relationship("Usuario", back_populates="sesiones")


class Intencion(Base):
    __tablename__ = "intencion"

    id_intencion      = Column(Integer, primary_key=True, autoincrement=True)
    nombre            = Column(String(80), unique=True, nullable=False)
    descripcion       = Column(Text)
    categoria         = Column(String(50))
    respuesta_template = Column(Text)
    activa            = Column(Boolean, default=True)

    mensajes = relationship("Mensaje", back_populates="intencion")


class Conversacion(Base):
    __tablename__ = "conversacion"

    id_conversacion = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario      = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    canal           = Column(Enum(CanalConversacion), default=CanalConversacion.web)
    fecha_inicio    = Column(DateTime, default=datetime.utcnow)
    fecha_fin       = Column(DateTime)
    estado          = Column(Enum(EstadoConversacion), default=EstadoConversacion.activa)
    idioma          = Column(String(5), default="es")
    resumen_ia      = Column(Text)

    usuario    = relationship("Usuario", back_populates="conversaciones")
    mensajes   = relationship("Mensaje", back_populates="conversacion")
    solicitudes = relationship("SolicitudServicio", back_populates="conversacion")
    quejas     = relationship("QuejaReclamo", back_populates="conversacion")
    feedback   = relationship("Feedback", back_populates="conversacion", uselist=False)
    metrica    = relationship("MetricaAtencion", back_populates="conversacion", uselist=False)


class Mensaje(Base):
    __tablename__ = "mensaje"

    id_mensaje      = Column(Integer, primary_key=True, autoincrement=True)
    id_conversacion = Column(Integer, ForeignKey("conversacion.id_conversacion"), nullable=False)
    id_intencion    = Column(Integer, ForeignKey("intencion.id_intencion"))
    rol             = Column(Enum(RolMensaje), nullable=False)
    contenido       = Column(Text, nullable=False)
    tokens_usados   = Column(Integer, default=0)
    timestamp       = Column(DateTime, default=datetime.utcnow)
    confianza_ia    = Column(Float)

    conversacion = relationship("Conversacion", back_populates="mensajes")
    intencion    = relationship("Intencion", back_populates="mensajes")


class SolicitudServicio(Base):
    __tablename__ = "solicitud_servicio"

    id_solicitud    = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario      = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    id_conversacion = Column(Integer, ForeignKey("conversacion.id_conversacion"))
    tipo_servicio   = Column(Enum(TipoServicio), nullable=False)
    descripcion     = Column(Text)
    estado          = Column(Enum(EstadoSolicitud), default=EstadoSolicitud.pendiente)
    fecha_creacion  = Column(DateTime, default=datetime.utcnow)
    fecha_resolucion = Column(DateTime)

    conversacion = relationship("Conversacion", back_populates="solicitudes")


class QuejaReclamo(Base):
    __tablename__ = "queja_reclamo"

    id_queja           = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario         = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    id_conversacion    = Column(Integer, ForeignKey("conversacion.id_conversacion"))
    motivo             = Column(String(120), nullable=False)
    descripcion_detalle = Column(Text)
    prioridad          = Column(Enum(PrioridadQueja), default=PrioridadQueja.media)
    estado             = Column(Enum(EstadoSolicitud), default=EstadoSolicitud.pendiente)
    fecha_apertura     = Column(DateTime, default=datetime.utcnow)
    fecha_cierre       = Column(DateTime)

    usuario      = relationship("Usuario", back_populates="quejas")
    conversacion = relationship("Conversacion", back_populates="quejas")


class Pago(Base):
    __tablename__ = "pago"

    id_pago            = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario         = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    id_plan            = Column(Integer, ForeignKey("plan_servicio.id_plan"))
    monto              = Column(DECIMAL(10, 2), nullable=False)
    metodo_pago        = Column(Enum(MetodoPago))
    estado_pago        = Column(Enum(EstadoPago), default=EstadoPago.pendiente)
    referencia_externa = Column(String(120))
    fecha_pago         = Column(DateTime, default=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="pagos")
    plan    = relationship("PlanServicio", back_populates="pagos")


class Feedback(Base):
    __tablename__ = "feedback"

    id_feedback     = Column(Integer, primary_key=True, autoincrement=True)
    id_conversacion = Column(Integer, ForeignKey("conversacion.id_conversacion"), unique=True)
    id_usuario      = Column(Integer, ForeignKey("usuario.id_usuario"))
    calificacion    = Column(SmallInteger, nullable=False)   # 1-5
    comentario      = Column(Text)
    fecha           = Column(DateTime, default=datetime.utcnow)

    conversacion = relationship("Conversacion", back_populates="feedback")
    usuario      = relationship("Usuario", back_populates="feedbacks")


class MetricaAtencion(Base):
    __tablename__ = "metrica_atencion"

    id_metrica              = Column(Integer, primary_key=True, autoincrement=True)
    id_conversacion         = Column(Integer, ForeignKey("conversacion.id_conversacion"), unique=True)
    tiempo_respuesta_seg    = Column(Float)
    tasa_resolucion         = Column(Float)
    mensajes_totales        = Column(Integer, default=0)
    escalado_agente         = Column(Boolean, default=False)
    categoria_predominante  = Column(String(80))
    tokens_totales_usados   = Column(Integer, default=0)
    costo_ia_usd            = Column(DECIMAL(8, 6), default=0)
    fecha_calculo           = Column(DateTime, default=datetime.utcnow)

    conversacion = relationship("Conversacion", back_populates="metrica")
