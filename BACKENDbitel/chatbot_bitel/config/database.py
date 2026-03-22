# config/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from config.config import Config

Base = declarative_base()


class DatabaseManager:
    """
    Singleton que gestiona la conexión a MySQL con SQLAlchemy.
    Diagrama de clases → clase DatabaseManager
    """

    _instance: "DatabaseManager | None" = None

    def __init__(self):
        self.engine = create_engine(
            Config.DATABASE_URL,
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=Config.DEBUG,
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
        )

    @classmethod
    def get_instance(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_session(self) -> Session:
        return self.SessionLocal()

    def create_tables(self) -> None:
        """Crea todas las tablas definidas en los modelos."""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Tablas creadas correctamente.")

    def close(self) -> None:
        self.engine.dispose()
