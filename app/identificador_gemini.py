"""Identificación de animales con la API de Gemini (Google), pensada para su nivel gratuito.

Solo recibe la foto de un animal, ya normalizada (sin EXIF ni GPS). Nunca se usa para fotos de lesiones ni
síntomas: en el nivel gratuito Google puede usar el contenido para mejorar sus productos y puede ser revisado
por personas, lo que no es aceptable para datos de salud (Ley 21.719).
"""
import base64
import logging

import httpx
from pydantic import ValidationError

from app.analizador import AnalisisNoDisponible
from app.prompts import SYSTEM_PROMPT_IDENTIFICACION, TEXTO_IDENTIFICACION, esquema_identificacion
from app.schemas import IdentificacionIA

log = logging.getLogger(__name__)
URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
REINTENTAR_CON_OTRO_MODELO = {404, 429, 500, 503}


def _sin_additional_properties(esquema):
    """Gemini acepta un subconjunto de JSON Schema; se quita lo que no aporta (Pydantic valida igual)."""
    if isinstance(esquema, dict):
        return {k: _sin_additional_properties(v) for k, v in esquema.items() if k != "additionalProperties"}
    if isinstance(esquema, list):
        return [_sin_additional_properties(v) for v in esquema]
    return esquema


class IdentificadorGemini:
    def __init__(self, api_key: str, modelos: list[str], timeout: float, cliente: httpx.Client | None = None):
        if not modelos:
            raise ValueError("Falta al menos un modelo de Gemini")
        self.modelos = modelos
        self.cliente = cliente or httpx.Client(timeout=timeout, headers={"x-goog-api-key": api_key})
        self._esquema = _sin_additional_properties(esquema_identificacion())

    def _cuerpo(self, foto: bytes) -> dict:
        return {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT_IDENTIFICACION}]},
            "contents": [{"role": "user", "parts": [
                {"inlineData": {"mimeType": "image/jpeg", "data": base64.standard_b64encode(foto).decode()}},
                {"text": TEXTO_IDENTIFICACION},
            ]}],
            "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": self._esquema,
                                 "temperature": 0.2},
        }

    def identificar(self, foto: bytes) -> IdentificacionIA:
        cuerpo = self._cuerpo(foto)
        ultimo_error = "sin modelos"
        for modelo in self.modelos:
            try:
                r = self.cliente.post(URL.format(modelo=modelo), json=cuerpo)
            except httpx.HTTPError as e:
                log.warning("Gemini no respondió (%s): %s", modelo, type(e).__name__)
                ultimo_error = type(e).__name__
                continue
            if r.status_code in REINTENTAR_CON_OTRO_MODELO:
                log.warning("Gemini %s respondió %s; pruebo el siguiente modelo", modelo, r.status_code)
                ultimo_error = f"HTTP {r.status_code}"
                continue
            if r.status_code != 200:
                log.warning("Gemini %s respondió %s", modelo, r.status_code)
                raise AnalisisNoDisponible(f"Gemini respondió {r.status_code}")
            return self._leer(r.json())
        raise AnalisisNoDisponible(f"Gemini no disponible ({ultimo_error})")

    @staticmethod
    def _leer(datos: dict) -> IdentificacionIA:
        if (datos.get("promptFeedback") or {}).get("blockReason"):
            raise AnalisisNoDisponible("Gemini bloqueó la foto")
        candidatos = datos.get("candidates") or []
        if not candidatos:
            raise AnalisisNoDisponible("Gemini no devolvió contenido")
        c = candidatos[0]
        if c.get("finishReason") not in (None, "STOP"):
            raise AnalisisNoDisponible(f"Respuesta incompleta ({c.get('finishReason')})")
        texto = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought"))
        try:
            return IdentificacionIA.model_validate_json(texto)
        except ValidationError as e:
            log.warning("Respuesta de Gemini no cumple el esquema (%d errores)", e.error_count())
            raise AnalisisNoDisponible("Respuesta de Gemini inválida") from e
