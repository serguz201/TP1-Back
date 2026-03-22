# app/services/chat_service.py
from datetime import datetime
from typing import List
from app.services.ia_service import IAService
from app.repositories.repositories import (
    ConversacionRepository, MensajeRepository, IntencionRepository
)
from app.models.models import Conversacion, Mensaje, RolMensaje, EstadoConversacion


class ChatService:
    """
    Orquesta el flujo completo del chat:
    recibe mensaje → detecta intención → llama IA → guarda → devuelve respuesta.
    Diagrama de clases → clase ChatService
    """

    def __init__(self, session):
        self._ia_service = IAService()
        self._conv_repo = ConversacionRepository(session)
        self._msg_repo = MensajeRepository(session)
        self._intent_repo = IntencionRepository(session)

    def process_message(self, id_conversacion: int, texto_usuario: str) -> dict:
        """
        Flujo principal:
        1. Detecta intención
        2. Obtiene contexto (historial)
        3. Llama a GPT
        4. Guarda ambos mensajes
        5. Retorna respuesta
        """
        # 1. Detectar intención (Fase 1: keywords / Fase 2: ANN)
        intencion_nombre = self._ia_service.detect_intent_keywords(texto_usuario)
        intencion = self._intent_repo.get_by_nombre(intencion_nombre)
        id_intencion = intencion.id_intencion if intencion else None

        # 2. Guardar mensaje del usuario
        msg_usuario = Mensaje(
            id_conversacion=id_conversacion,
            id_intencion=id_intencion,
            rol=RolMensaje.user,
            contenido=texto_usuario,
            confianza_ia=1.0 if intencion else 0.0,
        )
        self._msg_repo.save(msg_usuario)

        # 3. Obtener historial y construir prompt
        historial = self.get_context(id_conversacion)
        messages = self._ia_service.build_prompt(historial, texto_usuario)

        # 4. Llamar a GPT
        resultado_ia = self._ia_service.generate_response(messages)

        # 5. Guardar respuesta del bot
        msg_bot = Mensaje(
            id_conversacion=id_conversacion,
            id_intencion=id_intencion,
            rol=RolMensaje.bot,
            contenido=resultado_ia["text"],
            tokens_usados=resultado_ia["tokens"],
        )
        self._msg_repo.save(msg_bot)

        return {
            "respuesta": resultado_ia["text"],
            "intencion": intencion_nombre,
            "tokens": resultado_ia["tokens"],
        }

    def get_context(self, id_conversacion: int) -> List[dict]:
        """Retorna el historial de mensajes como lista de dicts."""
        mensajes = self._msg_repo.get_ultimos(id_conversacion, n=10)
        mensajes.reverse()  # orden cronológico
        return [
            {"rol": m.rol.value, "contenido": m.contenido}
            for m in mensajes
        ]

    def new_conversation(self, id_usuario: int, canal: str = "web") -> Conversacion:
        """Crea una nueva conversación para el usuario."""
        conv = Conversacion(
            id_usuario=id_usuario,
            canal=canal,
        )
        return self._conv_repo.save(conv)

    def get_history(self, id_conversacion: int) -> List[dict]:
        """Retorna todos los mensajes de una conversación."""
        mensajes = self._msg_repo.get_by_conversacion(id_conversacion)
        return [
            {
                "id": m.id_mensaje,
                "rol": m.rol.value,
                "contenido": m.contenido,
                "timestamp": m.timestamp.isoformat(),
                "intencion": m.intencion.nombre if m.intencion else None,
            }
            for m in mensajes
        ]

    def close_conversation(self, id_conversacion: int) -> bool:
        """Cierra una conversación activa."""
        conv = self._conv_repo.get_by_id(id_conversacion)
        if conv:
            conv.estado = EstadoConversacion.resuelta
            conv.fecha_fin = datetime.utcnow()
            self._conv_repo.update(conv)
            return True
        return False
