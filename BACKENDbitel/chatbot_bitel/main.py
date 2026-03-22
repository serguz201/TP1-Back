# app.py  ←  PUNTO DE ENTRADA
from flask import Flask, jsonify
from flask_cors import CORS
from config.config import Config
from config.database import DatabaseManager
from app.middleware.auth_middleware import LoggerMiddleware

# Importar modelos para que SQLAlchemy los registre
import app.models.models  # noqa


def create_app() -> Flask:
    """
    Factory que crea y configura la aplicación Flask.
    Diagrama de clases → clase App
    """
    flask_app = Flask(__name__)
    flask_app.config["SECRET_KEY"] = Config.SECRET_KEY
    flask_app.config["DEBUG"] = Config.DEBUG

    # CORS para Angular (frontend)
    CORS(flask_app, resources={r"/api/*": {"origins": "*"}})

    # Middleware de logging
    mw = LoggerMiddleware(flask_app)
    flask_app.before_request(mw.before_request)
    flask_app.after_request(mw.after_request)

    # Registrar blueprints (controllers)
    _register_blueprints(flask_app)

    # Crear tablas en la BD
    db = DatabaseManager.get_instance()
    db.create_tables()

    return flask_app


def _register_blueprints(flask_app: Flask):
    from app.controllers.auth_controller import auth_bp
    from app.controllers.controllers import (
        chat_bp, usuario_bp, queja_bp, pago_bp, metrica_bp
    )

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(chat_bp)
    flask_app.register_blueprint(usuario_bp)
    flask_app.register_blueprint(queja_bp)
    flask_app.register_blueprint(pago_bp)
    flask_app.register_blueprint(metrica_bp)

    # Health check
    @flask_app.route("/api/health")
    def health():
        return jsonify({"status": "ok", "version": "1.0.0"}), 200


# ── Arranque ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    application = create_app()
    application.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG,
        use_reloader=False,
    )
