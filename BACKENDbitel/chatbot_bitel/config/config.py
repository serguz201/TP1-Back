# config/config.py
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Centraliza todas las variables de entorno del proyecto.
    Diagrama de clases → clase Config
    """

    # Base de datos
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost:3306/chatbot_bitel")

    # DeepSeek (proveedor activo)
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "deepseek-chat")
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", 1000))

    # OpenAI (respaldo)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev_secret_key")
    JWT_EXPIRY: int = int(os.getenv("JWT_EXPIRY_HOURS", 24))

    # Flask
    DEBUG: bool = os.getenv("FLASK_DEBUG", "True") == "True"
    PORT: int = int(os.getenv("PORT", 5000))
