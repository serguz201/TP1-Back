# app/services/ia_service.py
from typing import List
from openai import OpenAI
from config.config import Config

SYSTEM_PROMPT = """
Eres un asistente virtual de atención al cliente de Bitel, 
una operadora de telefonía móvil en Perú. 
Tu nombre es BitelBot.

Ayudas a los clientes con:
- Consulta de saldo y datos disponibles
- Información sobre planes y precios
- Reporte de fallas de red o cobertura
- Pagos y recargas
- Quejas y reclamos
- Portabilidad numérica
- Bloqueo de línea por robo o pérdida

Responde siempre en español, de forma clara, amigable y concisa.
Si no puedes resolver algo, ofrece escalarlo a un agente humano.
No inventes información. Si no tienes el dato, dilo.
"""


class IAService:
    """
    Conecta con la API de DeepSeek para generar respuestas.
    DeepSeek es compatible con el SDK de OpenAI (mismo cliente, distinto base_url).
    Modelo activo: deepseek-chat  —  Fase 2: integración ANN.
    Diagrama de clases → clase IAService
    """

    def __init__(self):
        # DeepSeek expone una API compatible con OpenAI.
        # Sólo cambia base_url y api_key; el resto del código no varía.
        self._client = OpenAI(
            api_key=Config.DEEPSEEK_API_KEY,
            base_url=Config.DEEPSEEK_BASE_URL,
        )
        self._model = Config.MODEL_NAME
        self._max_tokens = Config.MAX_TOKENS

    def generate_response(self, messages: List[dict]) -> dict:
        """
        Llama a la API de OpenAI con el historial de mensajes.

        Args:
            messages: Lista de dicts con 'role' y 'content'

        Returns:
            dict con 'text' (respuesta), 'tokens' usados
        """
        full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

        response = self._client.chat.completions.create(
            model=self._model,
            messages=full_messages,
            max_tokens=self._max_tokens,
            temperature=0.7,
        )

        return {
            "text": response.choices[0].message.content,
            "tokens": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
        }

    def build_prompt(self, historial: List[dict], query: str) -> List[dict]:
        """
        Construye la lista de mensajes para enviar a OpenAI.
        Incluye historial reciente + mensaje nuevo del usuario.
        """
        messages = []
        for msg in historial[-10:]:   # últimos 10 mensajes como contexto
            messages.append({
                "role": msg["rol"],
                "content": msg["contenido"],
            })
        messages.append({"role": "user", "content": query})
        return messages

    def detect_intent_keywords(self, texto: str) -> str:
        """
        Detección de intención por palabras clave (Fase 1).
        En Fase 2 esto será reemplazado por el modelo ANN entrenado.
        """
        texto = texto.lower()

        reglas = {
            "consulta_saldo":    ["saldo", "megas", "datos", "cuanto me queda", "gb"],
            "consulta_plan":     ["plan", "que plan", "mi plan", "contratado"],
            "reporte_falla_red": ["sin señal", "no tengo señal", "internet no", "falla", "caído"],
            "solicitud_pago":    ["pagar", "pago", "recarga", "recargar", "yape", "plin"],
            "cambio_plan":       ["cambiar plan", "pasarme", "upgrade", "mejor plan"],
            "consulta_precio":   ["cuanto cuesta", "precio", "cuál es el costo", "tarifa"],
            "queja_cobro":       ["cobraron de más", "cobro incorrecto", "error en cobro"],
            "bloqueo_linea":     ["bloquear", "perdí mi celular", "robaron", "bloqueén"],
            "portabilidad":      ["portabilidad", "traer mi número", "venir de claro", "migrar"],
            "consulta_cobertura":["cobertura", "señal en", "tienen señal", "funciona en"],
            "saludo":            ["hola", "buenos días", "buenas", "hi", "hey"],
            "despedida":         ["gracias", "hasta luego", "chao", "bye", "adios"],
        }

        for intencion, palabras in reglas.items():
            if any(p in texto for p in palabras):
                return intencion

        return "fuera_de_contexto"
