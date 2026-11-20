"""Análisis visual con IA. Se define una interfaz para poder cambiar de proveedor o simularlo en tests."""
import base64
import logging
from typing import Protocol

import anthropic
from pydantic import ValidationError

from app.prompts import (SYSTEM_PROMPT, SYSTEM_PROMPT_IDENTIFICACION, SYSTEM_PROMPT_SEGUIMIENTO, TEXTO_IDENTIFICACION,
                         esquema_analisis, esquema_comparacion, esquema_identificacion, texto_seguimiento,
                         texto_sintomas)
from app.schemas import AnalisisIA, ComparacionIA, IdentificacionIA, SeguimientoEntrada, Sintomas

log = logging.getLogger(__name__)


class AnalisisNoDisponible(Exception):
    """El análisis no se pudo completar. El caso sigue con reglas de síntomas y piso de seguridad."""


class Analizador(Protocol):
    def analizar(self, fotos: list[bytes], sintomas: Sintomas) -> AnalisisIA: ...

    def comparar(self, antes: list[bytes], ahora: list[bytes], sintomas: Sintomas,
                 entrada: SeguimientoEntrada, horas: float) -> ComparacionIA: ...

    def identificar(self, foto: bytes) -> IdentificacionIA: ...


class AnalizadorDeshabilitado:
    def analizar(self, fotos: list[bytes], sintomas: Sintomas) -> AnalisisIA:
        raise AnalisisNoDisponible("No hay ANTHROPIC_API_KEY configurada")

    def comparar(self, antes, ahora, sintomas, entrada, horas) -> ComparacionIA:
        raise AnalisisNoDisponible("No hay ANTHROPIC_API_KEY configurada")

    def identificar(self, foto: bytes) -> IdentificacionIA:
        raise AnalisisNoDisponible("No hay ANTHROPIC_API_KEY configurada")


class AnalizadorClaude:
    def __init__(self, api_key: str, modelo: str, timeout: float, cliente: anthropic.Anthropic | None = None):
        self.modelo = modelo
        self.cliente = cliente or anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=2)
        self._esquema = esquema_analisis()
        self._esquema_comp = esquema_comparacion()
        self._esquema_ident = esquema_identificacion()

    @staticmethod
    def _imagen(datos: bytes) -> dict:
        return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                            "data": base64.standard_b64encode(datos).decode()}}

    def analizar(self, fotos: list[bytes], sintomas: Sintomas) -> AnalisisIA:
        contenido = [self._imagen(f) for f in fotos]
        contenido.append({"type": "text", "text": texto_sintomas(sintomas, len(fotos))})
        return self._pedir(SYSTEM_PROMPT, contenido, self._esquema, AnalisisIA)

    def comparar(self, antes: list[bytes], ahora: list[bytes], sintomas: Sintomas,
                 entrada: SeguimientoEntrada, horas: float) -> ComparacionIA:
        contenido = [self._imagen(f) for f in antes + ahora]
        contenido.append({"type": "text", "text": texto_seguimiento(sintomas, entrada, horas, len(antes), len(ahora))})
        return self._pedir(SYSTEM_PROMPT_SEGUIMIENTO, contenido, self._esquema_comp, ComparacionIA)

    def identificar(self, foto: bytes) -> IdentificacionIA:
        contenido = [self._imagen(foto), {"type": "text", "text": TEXTO_IDENTIFICACION}]
        return self._pedir(SYSTEM_PROMPT_IDENTIFICACION, contenido, self._esquema_ident, IdentificacionIA)

    def _pedir(self, system: str, contenido: list[dict], esquema: dict, modelo_salida):
        try:
            respuesta = self.cliente.messages.create(
                model=self.modelo,
                max_tokens=16000,
                # El prompt es estático: se cachea para bajar costo y latencia
                system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": contenido}],
                output_config={"format": {"type": "json_schema", "schema": esquema}},
            )
        except anthropic.APIError as e:
            log.warning("Fallo de la API de IA: %s", type(e).__name__)
            raise AnalisisNoDisponible("Error al llamar al servicio de IA") from e

        if respuesta.stop_reason in {"refusal", "max_tokens"}:
            log.warning("Respuesta de IA no utilizable: stop_reason=%s", respuesta.stop_reason)
            raise AnalisisNoDisponible(f"Respuesta incompleta ({respuesta.stop_reason})")

        texto = next((b.text for b in respuesta.content if b.type == "text"), None)
        if not texto:
            raise AnalisisNoDisponible("La IA no devolvió contenido")
        try:
            return modelo_salida.model_validate_json(texto)
        except ValidationError as e:
            log.warning("Respuesta de IA no cumple el esquema (%d errores)", e.error_count())
            raise AnalisisNoDisponible("Respuesta de IA inválida") from e


def crear_analizador(api_key: str | None, modelo: str, timeout: float) -> Analizador:
    if not api_key:
        log.warning("Sin ANTHROPIC_API_KEY: la app funcionará solo con reglas de síntomas.")
        return AnalizadorDeshabilitado()
    return AnalizadorClaude(api_key, modelo, timeout)
