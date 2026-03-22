# app/services/usuario_service.py
from app.repositories.repositories import UsuarioRepository, PlanRepository
from app.models.models import Usuario


class UsuarioService:
    """Diagrama de clases → clase UsuarioService"""

    def __init__(self, session):
        self._usuario_repo = UsuarioRepository(session)
        self._plan_repo = PlanRepository(session)

    def get_usuario(self, id_usuario: int) -> dict:
        u = self._usuario_repo.get_by_id(id_usuario)
        if not u:
            return None
        return {
            "id_usuario": u.id_usuario,
            "nombre": u.nombre,
            "apellido": u.apellido,
            "numero_telefono": u.numero_telefono,
            "email": u.email,
            "estado": u.estado.value,
            "fecha_registro": u.fecha_registro.isoformat(),
        }

    def get_saldo(self, id_usuario: int) -> dict:
        """
        En Fase 1 retorna datos del plan.
        En Fase 2 se conectará con API real de Bitel.
        """
        u = self._usuario_repo.get_by_id(id_usuario)
        if not u or not u.plan:
            return {"mensaje": "No tienes un plan activo."}
        p = u.plan
        return {
            "plan": p.nombre_plan,
            "gb_total": float(p.gb_datos),
            "precio_mensual": float(p.precio_mensual),
            "vigencia_dias": p.vigencia_dias,
        }

    def update_usuario(self, id_usuario: int, data: dict) -> dict:
        u = self._usuario_repo.get_by_id(id_usuario)
        if not u:
            return None
        for campo in ["nombre", "apellido", "email"]:
            if campo in data:
                setattr(u, campo, data[campo])
        self._usuario_repo.update(u)
        return self.get_usuario(id_usuario)

    def get_plan_activo(self, id_usuario: int):
        u = self._usuario_repo.get_by_id(id_usuario)
        return u.plan if u else None
