# app/controllers/chat_controller.py
from flask import Blueprint, request, jsonify, g
from app.services.chat_service import ChatService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")


@chat_bp.route("/nueva", methods=["POST"])
@token_required
def new_conversation():
    """POST /api/chat/nueva — inicia una conversación nueva"""
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = ChatService(session)
        canal = request.get_json().get("canal", "web")
        conv = svc.new_conversation(g.user_id, canal)
        return jsonify({"id_conversacion": conv.id_conversacion}), 201
    finally:
        session.close()


@chat_bp.route("/mensaje", methods=["POST"])
@token_required
def send_message():
    """
    POST /api/chat/mensaje
    body: {id_conversacion, mensaje}
    """
    data = request.get_json()
    if not data or not data.get("id_conversacion") or not data.get("mensaje"):
        return jsonify({"error": "id_conversacion y mensaje son requeridos"}), 400

    session = DatabaseManager.get_instance().get_session()
    try:
        svc = ChatService(session)
        resultado = svc.process_message(data["id_conversacion"], data["mensaje"])
        return jsonify(resultado), 200
    finally:
        session.close()


@chat_bp.route("/<int:id_conv>/historial", methods=["GET"])
@token_required
def get_history(id_conv: int):
    """GET /api/chat/<id>/historial"""
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = ChatService(session)
        historial = svc.get_history(id_conv)
        return jsonify({"historial": historial}), 200
    finally:
        session.close()


@chat_bp.route("/<int:id_conv>/cerrar", methods=["POST"])
@token_required
def close_conversation(id_conv: int):
    """POST /api/chat/<id>/cerrar"""
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = ChatService(session)
        svc.close_conversation(id_conv)
        return jsonify({"mensaje": "Conversación cerrada"}), 200
    finally:
        session.close()


# ─────────────────────────────────────────────────────────────────────────────

# app/controllers/usuario_controller.py
from flask import Blueprint, request, jsonify, g
from app.services.usuario_service import UsuarioService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

usuario_bp = Blueprint("usuario", __name__, url_prefix="/api/usuario")


@usuario_bp.route("/perfil", methods=["GET"])
@token_required
def get_profile():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = UsuarioService(session)
        return jsonify(svc.get_usuario(g.user_id)), 200
    finally:
        session.close()


@usuario_bp.route("/saldo", methods=["GET"])
@token_required
def get_saldo():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = UsuarioService(session)
        return jsonify(svc.get_saldo(g.user_id)), 200
    finally:
        session.close()


@usuario_bp.route("/perfil", methods=["PUT"])
@token_required
def update_profile():
    data = request.get_json()
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = UsuarioService(session)
        return jsonify(svc.update_usuario(g.user_id, data)), 200
    finally:
        session.close()


# ─────────────────────────────────────────────────────────────────────────────

# app/controllers/queja_controller.py
from flask import Blueprint, request, jsonify, g
from app.services.services import QuejaService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

queja_bp = Blueprint("queja", __name__, url_prefix="/api/quejas")


@queja_bp.route("/", methods=["POST"])
@token_required
def create_queja():
    data = request.get_json()
    data["id_usuario"] = g.user_id
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = QuejaService(session)
        return jsonify(svc.registrar_queja(data)), 201
    finally:
        session.close()


@queja_bp.route("/", methods=["GET"])
@token_required
def get_quejas():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = QuejaService(session)
        return jsonify({"quejas": svc.get_quejas_usuario(g.user_id)}), 200
    finally:
        session.close()


@queja_bp.route("/<int:id_queja>/cerrar", methods=["POST"])
@token_required
def close_queja(id_queja: int):
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = QuejaService(session)
        svc.cerrar_queja(id_queja)
        return jsonify({"mensaje": "Queja cerrada"}), 200
    finally:
        session.close()


# ─────────────────────────────────────────────────────────────────────────────

# app/controllers/pago_controller.py
from flask import Blueprint, request, jsonify, g
from app.services.services import PagoService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

pago_bp = Blueprint("pago", __name__, url_prefix="/api/pagos")


@pago_bp.route("/", methods=["POST"])
@token_required
def create_pago():
    data = request.get_json()
    data["id_usuario"] = g.user_id
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = PagoService(session)
        return jsonify(svc.create_pago(data)), 201
    finally:
        session.close()


@pago_bp.route("/", methods=["GET"])
@token_required
def get_pagos():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = PagoService(session)
        return jsonify({"pagos": svc.get_pagos(g.user_id)}), 200
    finally:
        session.close()


@pago_bp.route("/webhook", methods=["POST"])
def webhook_pago():
    """Webhook para recibir confirmación de pago externo (Yape, etc.)"""
    data = request.get_json()
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = PagoService(session)
        svc.actualizar_estado(data["id_pago"], data["estado"])
        return jsonify({"ok": True}), 200
    finally:
        session.close()


# ─────────────────────────────────────────────────────────────────────────────

# app/controllers/metrica_controller.py
from flask import Blueprint, jsonify
from app.services.services import MetricaService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

metrica_bp = Blueprint("metrica", __name__, url_prefix="/api/metricas")


@metrica_bp.route("/dashboard", methods=["GET"])
@token_required
def dashboard():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = MetricaService(session)
        return jsonify(svc.get_dashboard()), 200
    finally:
        session.close()


@metrica_bp.route("/tasa-resolucion", methods=["GET"])
@token_required
def tasa_resolucion():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = MetricaService(session)
        return jsonify({"tasa_resolucion_pct": svc.tasa_resolucion()}), 200
    finally:
        session.close()


@metrica_bp.route("/top-categorias", methods=["GET"])
@token_required
def top_categorias():
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = MetricaService(session)
        return jsonify({"categorias": svc.top_categorias()}), 200
    finally:
        session.close()
