# app/controllers/auth_controller.py
from flask import Blueprint, request, jsonify, g
from app.services.auth_service import AuthService
from app.middleware.auth_middleware import token_required
from config.database import DatabaseManager

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _get_auth_service():
    session = DatabaseManager.get_instance().get_session()
    return AuthService(session), session


@auth_bp.route("/login", methods=["POST"])
def login():
    """POST /api/auth/login  — body: {numero_telefono, password}"""
    data = request.get_json()
    if not data or not data.get("numero_telefono") or not data.get("password"):
        return jsonify({"error": "numero_telefono y password son requeridos"}), 400

    svc, session = _get_auth_service()
    try:
        usuario = svc.authenticate(data["numero_telefono"], data["password"])
        if not usuario:
            return jsonify({"error": "Credenciales incorrectas"}), 401

        token_data = svc.generate_jwt(usuario["id_usuario"], ip=request.remote_addr)
        return jsonify({"usuario": usuario, "token": token_data}), 200
    finally:
        session.close()


@auth_bp.route("/logout", methods=["POST"])
@token_required
def logout():
    """POST /api/auth/logout — Header: Authorization Bearer <token>"""
    token = request.headers.get("Authorization", "").split(" ")[1]
    svc, session = _get_auth_service()
    try:
        svc.invalidate_session(token)
        return jsonify({"mensaje": "Sesión cerrada correctamente"}), 200
    finally:
        session.close()


@auth_bp.route("/me", methods=["GET"])
@token_required
def me():
    """GET /api/auth/me — retorna datos del usuario autenticado"""
    from app.services.usuario_service import UsuarioService
    session = DatabaseManager.get_instance().get_session()
    try:
        svc = UsuarioService(session)
        usuario = svc.get_usuario(g.user_id)
        return jsonify(usuario), 200
    finally:
        session.close()


# ← AQUÍ al final, al mismo nivel
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not data.get("numero_telefono") or not data.get("password") or not data.get("nombre"):
        return jsonify({"error": "numero_telefono, password y nombre son requeridos"}), 400

    svc, session = _get_auth_service()
    try:
        usuario, error = svc.register(data)
        if error:
            return jsonify({"error": error}), 409
        return jsonify({"mensaje": "Usuario registrado correctamente", "usuario": usuario}), 201
    finally:
        session.close()