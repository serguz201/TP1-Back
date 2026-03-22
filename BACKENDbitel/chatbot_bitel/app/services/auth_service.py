# app/services/auth_service.py
from datetime import datetime, timedelta
from typing import Optional
import jwt
import bcrypt
from config.config import Config
from app.repositories.repositories import UsuarioRepository, SesionRepository
from app.models.models import Sesion
from app.models.models import Usuario

class AuthService:
    """
    Lógica de autenticación: JWT, hash de contraseñas, sesiones.
    Diagrama de clases → clase AuthService
    """

    def __init__(self, session):
        self._usuario_repo = UsuarioRepository(session)
        self._sesion_repo = SesionRepository(session)
        self._jwt_secret = Config.SECRET_KEY

    def authenticate(self, numero_telefono: str, password: str) -> Optional[dict]:
        """Valida credenciales y retorna datos del usuario si son correctas."""
        usuario = self._usuario_repo.get_by_telefono(numero_telefono)
        if not usuario:
            return None
        if not self._verify_password(password, usuario.password_hash):
            return None
        return {
            "id_usuario": usuario.id_usuario,
            "nombre": usuario.nombre,
            "numero_telefono": usuario.numero_telefono,
            "email": usuario.email,
        }

    def generate_jwt(self, id_usuario: int, ip: str = None) -> dict:
        """Genera token JWT y lo persiste en la tabla Sesion."""
        expiracion = datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRY)
        payload = {
            "sub": id_usuario,
            "exp": expiracion,
            "iat": datetime.utcnow(),
        }
        token = jwt.encode(payload, self._jwt_secret, algorithm="HS256")

        sesion = Sesion(
            id_usuario=id_usuario,
            token=token,
            fecha_expiracion=expiracion,
            ip_origen=ip,
        )
        self._sesion_repo.save(sesion)
        return {"token": token, "expira": expiracion.isoformat()}

    def verify_jwt(self, token: str) -> Optional[dict]:
        """Verifica y decodifica el JWT. Retorna payload o None si es inválido."""
        try:
            payload = jwt.decode(token, self._jwt_secret, algorithms=["HS256"])
            # Verificar que la sesión siga activa en BD
            sesion = self._sesion_repo.get_by_token(token)
            if not sesion or not sesion.activa:
                return None
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def invalidate_session(self, token: str) -> bool:
        """Invalida el token (logout)."""
        sesion = self._sesion_repo.get_by_token(token)
        if sesion:
            sesion.activa = False
            self._sesion_repo.update(sesion)
            return True
        return False

    def hash_password(self, password: str) -> str:
        """Genera hash bcrypt de la contraseña."""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    def _verify_password(self, password: str, hashed: str) -> bool:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    
    def _verify_password(self, password: str, hashed: str) -> bool:
        return bcrypt.checkpw(password.encode(), hashed.encode())

    def register(self, data: dict) -> tuple:   # ← 4 espacios de indentación
        """Registra un nuevo usuario."""
        if self._usuario_repo.get_by_telefono(data["numero_telefono"]):
            return None, "El número de teléfono ya está registrado"

        usuario = Usuario(
            numero_telefono=data["numero_telefono"],
            email=data.get("email"),
            nombre=data["nombre"],
            apellido=data.get("apellido"),
            dni=data.get("dni"),
            password_hash=self.hash_password(data["password"]),
            id_plan=data.get("id_plan"),
        )
        self._usuario_repo.save(usuario)
        return {"id_usuario": usuario.id_usuario, "nombre": usuario.nombre}, None
    


