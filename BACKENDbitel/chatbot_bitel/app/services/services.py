# app/services/queja_service.py
from datetime import datetime
from typing import List
from app.repositories.repositories import QuejaRepository
from app.models.models import QuejaReclamo, PrioridadQueja, EstadoSolicitud


class QuejaService:
    """Diagrama de clases → clase QuejaService"""

    def __init__(self, session):
        self._queja_repo = QuejaRepository(session)

    def registrar_queja(self, data: dict) -> dict:
        prioridad = self.asignar_prioridad(data.get("motivo", ""))
        queja = QuejaReclamo(
            id_usuario=data["id_usuario"],
            id_conversacion=data.get("id_conversacion"),
            motivo=data["motivo"],
            descripcion_detalle=data.get("descripcion"),
            prioridad=prioridad,
        )
        q = self._queja_repo.save(queja)
        return {"id_queja": q.id_queja, "prioridad": prioridad.value, "estado": q.estado.value}

    def get_quejas_usuario(self, id_usuario: int) -> List[dict]:
        quejas = self._queja_repo.get_by_usuario(id_usuario)
        return [
            {
                "id_queja": q.id_queja,
                "motivo": q.motivo,
                "prioridad": q.prioridad.value,
                "estado": q.estado.value,
                "fecha_apertura": q.fecha_apertura.isoformat(),
            }
            for q in quejas
        ]

    def asignar_prioridad(self, motivo: str) -> PrioridadQueja:
        motivo = motivo.lower()
        if any(p in motivo for p in ["sin señal", "robo", "estafa", "fraude", "emergencia"]):
            return PrioridadQueja.alta
        if any(p in motivo for p in ["cobro", "factura", "pago", "descuento"]):
            return PrioridadQueja.media
        return PrioridadQueja.baja

    def cerrar_queja(self, id_queja: int) -> bool:
        q = self._queja_repo.get_by_id(id_queja)
        if q:
            q.estado = EstadoSolicitud.resuelta
            q.fecha_cierre = datetime.utcnow()
            self._queja_repo.update(q)
            return True
        return False


# ─────────────────────────────────────────────────────────────────────────────

# app/services/pago_service.py
from typing import List
from app.repositories.repositories import PagoRepository
from app.models.models import Pago, EstadoPago


class PagoService:
    """Diagrama de clases → clase PagoService"""

    def __init__(self, session):
        self._pago_repo = PagoRepository(session)

    def create_pago(self, data: dict) -> dict:
        pago = Pago(
            id_usuario=data["id_usuario"],
            id_plan=data.get("id_plan"),
            monto=data["monto"],
            metodo_pago=data.get("metodo_pago"),
            referencia_externa=data.get("referencia"),
        )
        p = self._pago_repo.save(pago)
        return {"id_pago": p.id_pago, "estado": p.estado_pago.value}

    def get_pagos(self, id_usuario: int) -> List[dict]:
        pagos = self._pago_repo.get_by_usuario(id_usuario)
        return [
            {
                "id_pago": p.id_pago,
                "monto": float(p.monto),
                "metodo": p.metodo_pago.value if p.metodo_pago else None,
                "estado": p.estado_pago.value,
                "fecha": p.fecha_pago.isoformat(),
            }
            for p in pagos
        ]

    def actualizar_estado(self, id_pago: int, estado: str) -> bool:
        pago = self._pago_repo.get_by_id(id_pago)
        if pago:
            pago.estado_pago = EstadoPago(estado)
            self._pago_repo.update(pago)
            return True
        return False


# ─────────────────────────────────────────────────────────────────────────────

# app/services/metrica_service.py
from datetime import datetime
from app.repositories.repositories import MetricaRepository, MensajeRepository, ConversacionRepository
from app.models.models import MetricaAtencion


class MetricaService:
    """Diagrama de clases → clase MetricaService"""

    def __init__(self, session):
        self._metrica_repo = MetricaRepository(session)
        self._msg_repo = MensajeRepository(session)
        self._conv_repo = ConversacionRepository(session)

    def calcular(self, id_conversacion: int) -> dict:
        """Calcula y guarda métricas al cerrar una conversación."""
        mensajes = self._msg_repo.get_by_conversacion(id_conversacion)
        conv = self._conv_repo.get_by_id(id_conversacion)

        if not mensajes or not conv:
            return {}

        tokens_totales = sum(m.tokens_usados or 0 for m in mensajes)
        # Costo estimado GPT-4o: ~$0.005 por 1K tokens
        costo = (tokens_totales / 1000) * 0.005

        tiempo_seg = None
        if conv.fecha_fin and conv.fecha_inicio:
            tiempo_seg = (conv.fecha_fin - conv.fecha_inicio).total_seconds()

        # Intención más frecuente
        intenciones = [m.intencion.nombre for m in mensajes if m.intencion]
        categoria_pred = max(set(intenciones), key=intenciones.count) if intenciones else None

        metrica = MetricaAtencion(
            id_conversacion=id_conversacion,
            tiempo_respuesta_seg=tiempo_seg,
            mensajes_totales=len(mensajes),
            tokens_totales_usados=tokens_totales,
            costo_ia_usd=round(costo, 6),
            categoria_predominante=categoria_pred,
        )
        m = self._metrica_repo.save(metrica)
        return {"id_metrica": m.id_metrica, "tokens": tokens_totales, "costo_usd": float(costo)}

    def get_dashboard(self) -> dict:
        """Resumen global de métricas."""
        todas = self._metrica_repo.get_all()
        if not todas:
            return {"total_conversaciones": 0}
        return {
            "total_conversaciones": len(todas),
            "tokens_totales": sum(m.tokens_totales_usados or 0 for m in todas),
            "costo_total_usd": float(sum(m.costo_ia_usd or 0 for m in todas)),
            "promedio_mensajes": sum(m.mensajes_totales or 0 for m in todas) / len(todas),
        }

    def tasa_resolucion(self, rango_dias: int = 30) -> float:
        todas = self._metrica_repo.get_all()
        if not todas:
            return 0.0
        resueltas = sum(1 for m in todas if not m.escalado_agente)
        return round(resueltas / len(todas) * 100, 2)

    def tiempo_prom_respuesta(self) -> float:
        todas = self._metrica_repo.get_all()
        tiempos = [m.tiempo_respuesta_seg for m in todas if m.tiempo_respuesta_seg]
        return round(sum(tiempos) / len(tiempos), 2) if tiempos else 0.0

    def costo_ia_total(self) -> float:
        todas = self._metrica_repo.get_all()
        return float(sum(m.costo_ia_usd or 0 for m in todas))

    def top_categorias(self, n: int = 5) -> list:
        todas = self._metrica_repo.get_all()
        cats = [m.categoria_predominante for m in todas if m.categoria_predominante]
        conteo = {}
        for c in cats:
            conteo[c] = conteo.get(c, 0) + 1
        return sorted(conteo.items(), key=lambda x: x[1], reverse=True)[:n]
