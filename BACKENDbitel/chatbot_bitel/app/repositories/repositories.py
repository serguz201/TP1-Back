# app/repositories/repositories.py
from typing import List, Optional
from sqlalchemy.orm import Session
from app.repositories.base_repository import BaseRepository
from app.models.models import (
    Usuario, PlanServicio, Sesion, Conversacion,
    Mensaje, Intencion, SolicitudServicio, QuejaReclamo,
    Pago, Feedback, MetricaAtencion
)


class UsuarioRepository(BaseRepository[Usuario]):
    def __init__(self, session: Session):
        super().__init__(session, Usuario)

    def get_by_telefono(self, numero: str) -> Optional[Usuario]:
        return self._session.query(Usuario).filter_by(numero_telefono=numero).first()

    def get_by_email(self, email: str) -> Optional[Usuario]:
        return self._session.query(Usuario).filter_by(email=email).first()


class PlanRepository(BaseRepository[PlanServicio]):
    def __init__(self, session: Session):
        super().__init__(session, PlanServicio)

    def get_planes_activos(self) -> List[PlanServicio]:
        return self._session.query(PlanServicio).filter_by(activo=True).all()

    def get_by_precio_max(self, precio_max: float) -> List[PlanServicio]:
        return (
            self._session.query(PlanServicio)
            .filter(PlanServicio.precio_mensual <= precio_max, PlanServicio.activo == True)
            .all()
        )


class SesionRepository(BaseRepository[Sesion]):
    def __init__(self, session: Session):
        super().__init__(session, Sesion)

    def get_by_token(self, token: str) -> Optional[Sesion]:
        return self._session.query(Sesion).filter_by(token=token, activa=True).first()

    def invalidar_sesiones_usuario(self, id_usuario: int) -> None:
        self._session.query(Sesion).filter_by(id_usuario=id_usuario).update({"activa": False})
        self._session.commit()


class ConversacionRepository(BaseRepository[Conversacion]):
    def __init__(self, session: Session):
        super().__init__(session, Conversacion)

    def get_by_usuario(self, id_usuario: int) -> List[Conversacion]:
        return (
            self._session.query(Conversacion)
            .filter_by(id_usuario=id_usuario)
            .order_by(Conversacion.fecha_inicio.desc())
            .all()
        )

    def get_activa(self, id_usuario: int) -> Optional[Conversacion]:
        return (
            self._session.query(Conversacion)
            .filter_by(id_usuario=id_usuario, estado="activa")
            .first()
        )


class MensajeRepository(BaseRepository[Mensaje]):
    def __init__(self, session: Session):
        super().__init__(session, Mensaje)

    def get_by_conversacion(self, id_conversacion: int) -> List[Mensaje]:
        return (
            self._session.query(Mensaje)
            .filter_by(id_conversacion=id_conversacion)
            .order_by(Mensaje.timestamp.asc())
            .all()
        )

    def get_ultimos(self, id_conversacion: int, n: int = 10) -> List[Mensaje]:
        return (
            self._session.query(Mensaje)
            .filter_by(id_conversacion=id_conversacion)
            .order_by(Mensaje.timestamp.desc())
            .limit(n)
            .all()
        )


class IntencionRepository(BaseRepository[Intencion]):
    def __init__(self, session: Session):
        super().__init__(session, Intencion)

    def get_by_nombre(self, nombre: str) -> Optional[Intencion]:
        return self._session.query(Intencion).filter_by(nombre=nombre).first()

    def get_activas(self) -> List[Intencion]:
        return self._session.query(Intencion).filter_by(activa=True).all()


class QuejaRepository(BaseRepository[QuejaReclamo]):
    def __init__(self, session: Session):
        super().__init__(session, QuejaReclamo)

    def get_by_usuario(self, id_usuario: int) -> List[QuejaReclamo]:
        return self._session.query(QuejaReclamo).filter_by(id_usuario=id_usuario).all()

    def get_pendientes(self) -> List[QuejaReclamo]:
        return self._session.query(QuejaReclamo).filter_by(estado="pendiente").all()


class PagoRepository(BaseRepository[Pago]):
    def __init__(self, session: Session):
        super().__init__(session, Pago)

    def get_by_usuario(self, id_usuario: int) -> List[Pago]:
        return (
            self._session.query(Pago)
            .filter_by(id_usuario=id_usuario)
            .order_by(Pago.fecha_pago.desc())
            .all()
        )


class FeedbackRepository(BaseRepository[Feedback]):
    def __init__(self, session: Session):
        super().__init__(session, Feedback)

    def get_by_conversacion(self, id_conversacion: int) -> Optional[Feedback]:
        return self._session.query(Feedback).filter_by(id_conversacion=id_conversacion).first()


class MetricaRepository(BaseRepository[MetricaAtencion]):
    def __init__(self, session: Session):
        super().__init__(session, MetricaAtencion)

    def get_by_conversacion(self, id_conversacion: int) -> Optional[MetricaAtencion]:
        return self._session.query(MetricaAtencion).filter_by(id_conversacion=id_conversacion).first()
