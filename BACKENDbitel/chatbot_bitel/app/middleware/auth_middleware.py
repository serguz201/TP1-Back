# app/middleware/auth_middleware.py
import logging
from functools import wraps
from flask import request, jsonify, g
from app.services.auth_service import AuthService
from config.database import DatabaseManager

logger = logging.getLogger(__name__)


def token_required(f):
    """
    Decorador que protege los endpoints con JWT.
    Uso: @token_required encima de cualquier route.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"error": "Token requerido"}), 401

        session = DatabaseManager.get_instance().get_session()
        try:
            auth_svc = AuthService(session)
            payload = auth_svc.verify_jwt(token)
            if not payload:
                return jsonify({"error": "Token inválido o expirado"}), 401
            g.user_id = payload["sub"]
        finally:
            session.close()

        return f(*args, **kwargs)
    return decorated


class LoggerMiddleware:
    """
    Middleware de trazabilidad: registra cada request/response.
    Diagrama de clases → clase LoggerMiddleware
    """

    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("chatbot_bitel")
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
        )

    def before_request(self):
        self.logger.info(f"→ {request.method} {request.path} | IP: {request.remote_addr}")

    def after_request(self, response):
        self.logger.info(f"← {response.status_code} {request.path}")
        return response

    @staticmethod
    def log_ia_call(prompt_tokens: int, completion_tokens: int, intencion: str):
        logger.info(
            f"[IA] intención={intencion} | "
            f"prompt_tokens={prompt_tokens} | "
            f"completion_tokens={completion_tokens}"
        )
