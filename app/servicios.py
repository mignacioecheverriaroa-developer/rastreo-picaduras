"""Casos de uso. No conocen HTTP: reciben datos ya validados y devuelven modelos."""
import base64
import hashlib
import hmac
import logging
import secrets
import uuid
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import imagenes
from app.analizador import Analizador, AnalisisNoDisponible
from app.cifrado import Cifrador
from app.config import Settings
from app.db import Caso, ahora
from app.schemas import Resultado, SeguimientoEntrada, Sintomas, Urgencia
from app.triage import construir_resultado, construir_resultado_seguimiento

log = logging.getLogger(__name__)


class CasoNoEncontrado(Exception):
    pass


class EstadoInvalido(Exception):
    pass


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def crear_caso(db: Session, cfg: Settings, cifrador: Cifrador, fotos: list[bytes],
               consentimiento_ia: bool) -> tuple[Caso, str]:
    """Paso 1: la foto es lo primero. Valida y normaliza todas antes de guardar ninguna.
    Sin consentimiento para la IA no se reciben fotos (minimización: no se guardaría para nada)."""
    if not consentimiento_ia and fotos:
        raise ValueError("Sin autorización para el análisis con IA no se reciben fotos")
    normalizadas = [imagenes.normalizar(f, cfg.lado_max_px) for f in fotos]
    nombres = [imagenes.guardar(n, cfg.directorio_fotos, cifrador) for n in normalizadas]

    token = secrets.token_urlsafe(32)
    caso = Caso(id=uuid.uuid4().hex, token_hash=_hash(token), fotos=nombres,
                version_consentimiento=cfg.version_consentimiento, consentimiento_ia=consentimiento_ia)
    try:
        db.add(caso)
        db.commit()
    except Exception:
        _borrar_archivos(cfg.directorio_fotos, nombres)
        raise
    return caso, token


def obtener_caso(db: Session, cfg: Settings, caso_id: str, token: str | None) -> Caso:
    """Mismo error si no existe o si el token no corresponde: no se filtra qué casos existen."""
    caso = db.get(Caso, caso_id)
    if (caso is None or not token or not hmac.compare_digest(caso.token_hash, _hash(token))
            or _vencido(caso, cfg)):
        raise CasoNoEncontrado
    return caso


def analizar_caso(db: Session, cfg: Settings, cifrador: Cifrador, caso: Caso, sintomas: Sintomas,
                  analizador: Analizador, ia_habilitada: bool = True) -> Resultado:
    """Paso 2: síntomas + análisis visual. Si la IA falla o no fue autorizada, el resultado igual se
    entrega con las reglas de síntomas y un piso de precaución."""
    if caso.bloqueado:
        raise EstadoInvalido("Este caso está bloqueado temporalmente a tu solicitud.")
    if caso.estado != "esperando_sintomas":
        raise EstadoInvalido("Este caso ya fue analizado. Inicia un caso nuevo para otra lesión.")

    analisis = None
    if caso.consentimiento_ia and caso.fotos and ia_habilitada:
        try:
            fotos = [imagenes.leer(cfg.directorio_fotos, f, cifrador) for f in caso.fotos]
            analisis = analizador.analizar(fotos, sintomas)
        except AnalisisNoDisponible as e:
            log.info("Caso %s sin análisis visual: %s", caso.id, e)

    sin_suscripcion = caso.consentimiento_ia and bool(caso.fotos) and not ia_habilitada
    resultado = construir_resultado(sintomas, analisis, ia_autorizada=caso.consentimiento_ia,
                                    sin_suscripcion=sin_suscripcion)
    caso.sintomas = sintomas.model_dump()
    caso.resultado = resultado.model_dump(mode="json")
    caso.estado = "analizado"
    db.commit()
    return resultado


def _foto_export(cfg: Settings, cifrador: Cifrador, nombre: str) -> dict:
    return {"formato": "image/jpeg",
            "base64": base64.b64encode(imagenes.leer(cfg.directorio_fotos, nombre, cifrador)).decode()}


def exportar_caso(cfg: Settings, cifrador: Cifrador, caso: Caso) -> dict:
    """Derechos de acceso y portabilidad (Ley 21.719): todo lo que se guarda del caso, en un formato
    estructurado, de uso común y lectura mecánica (JSON), incluidas las fotos."""
    return {
        "formato": "rastreo-picaduras/exportacion-v1",
        "exportado_en": ahora().isoformat(),
        "responsable": {"nombre": cfg.responsable_nombre, "contacto": cfg.contacto_privacidad},
        "caso": {
            "id": caso.id,
            "creado_en": caso.creado_en.isoformat(),
            "se_borra_automaticamente_en_horas": cfg.retencion_horas,
            "consentimiento": {"version": caso.version_consentimiento, "analisis_con_ia": caso.consentimiento_ia,
                               "otorgado_en": caso.creado_en.isoformat()},
            "estado": caso.estado,
            "sintomas": caso.sintomas,
            "resultado": caso.resultado,
            "fotos": [_foto_export(cfg, cifrador, f) for f in caso.fotos],
            "seguimientos": [{**{k: v for k, v in s.items() if k != "fotos"},
                              "fotos": [_foto_export(cfg, cifrador, f) for f in s.get("fotos", [])]}
                             for s in (caso.seguimientos or [])],
        },
        "nota": "Las fotos fueron procesadas para eliminar metadatos (incluida la ubicación GPS).",
    }


def horas_desde(caso: Caso) -> float:
    creado = caso.creado_en if caso.creado_en.tzinfo else caso.creado_en.replace(tzinfo=ahora().tzinfo)
    return (ahora() - creado).total_seconds() / 3600


def puede_seguimiento(cfg: Settings, caso: Caso) -> bool:
    return (caso.estado == "analizado" and not caso.bloqueado
            and len(caso.seguimientos or []) < cfg.max_seguimientos)


def ultimo_resultado(caso: Caso) -> dict | None:
    return (caso.seguimientos or [{}])[-1].get("resultado") if caso.seguimientos else caso.resultado


def foto_inicial(cfg: Settings, cifrador: Cifrador, caso: Caso, indice: int) -> bytes:
    if not 0 <= indice < len(caso.fotos):
        raise CasoNoEncontrado
    return imagenes.leer(cfg.directorio_fotos, caso.fotos[indice], cifrador)


def _tiempo_actualizado(original: str, horas: float) -> str:
    if original in {"menos_1h", "1_6h", "6_24h"} and horas >= 12:
        return "1_3d"
    if original == "1_3d" and horas >= 48:
        return "mas_3d"
    return original


def agregar_seguimiento(db: Session, cfg: Settings, cifrador: Cifrador, caso: Caso, fotos: list[bytes],
                        entrada: SeguimientoEntrada, analizador: Analizador, ia_habilitada: bool = True) -> Resultado:
    """Control de evolución (la guía MINSAL pide vigilar 24-48 h). La urgencia nunca baja."""
    if not puede_seguimiento(cfg, caso):
        raise EstadoInvalido("Este caso no admite más seguimientos. Si la lesión empeora, consulta sin esperar.")
    if fotos and not caso.consentimiento_ia:
        raise ValueError("Sin autorización para el análisis con IA no se reciben fotos")

    horas = horas_desde(caso)
    base = Sintomas(**caso.sintomas)
    nuevos = set(base.sintomas) | set(entrada.sintomas) | ({"lesion_crece"} if entrada.paso_marca == "si" else set())
    sintomas = base.model_copy(update={"sintomas": sorted(nuevos),
                                       "tiempo_desde": _tiempo_actualizado(base.tiempo_desde, horas)})

    normalizadas = [imagenes.normalizar(f, cfg.lado_max_px) for f in fotos]
    nombres = [imagenes.guardar(n, cfg.directorio_fotos, cifrador) for n in normalizadas]
    comp = None
    if normalizadas and caso.fotos and ia_habilitada:
        try:
            antes = [imagenes.leer(cfg.directorio_fotos, f, cifrador) for f in caso.fotos]
            comp = analizador.comparar(antes, normalizadas, sintomas, entrada, horas)
        except AnalisisNoDisponible as e:
            log.info("Caso %s sin comparación visual: %s", caso.id, e)

    previo = ultimo_resultado(caso) or {}
    causas_previas = {c["id"] for c in previo.get("causas_posibles", [])
                      if c.get("probabilidad") in {"alta", "media"} or c.get("id") == "arana_rincon"}
    resultado = construir_resultado_seguimiento(
        sintomas, entrada, comp, Urgencia(previo.get("urgencia", "consulta_medica")), causas_previas,
        ia_autorizada=caso.consentimiento_ia, con_fotos=bool(normalizadas))
    if normalizadas and not ia_habilitada:
        resultado.ia_requiere_suscripcion = True

    try:
        caso.seguimientos = [*(caso.seguimientos or []), {
            "creado_en": ahora().isoformat(), "horas_desde_inicio": round(horas, 1), "fotos": nombres,
            "entrada": entrada.model_dump(), "resultado": resultado.model_dump(mode="json")}]
        db.commit()
    except Exception:
        _borrar_archivos(cfg.directorio_fotos, nombres)
        raise
    return resultado


def _todas_las_fotos(caso: Caso) -> list[str]:
    return list(caso.fotos) + [f for s in (caso.seguimientos or []) for f in s.get("fotos", [])]


def borrar_caso(db: Session, cfg: Settings, caso: Caso) -> None:
    _borrar_archivos(cfg.directorio_fotos, _todas_las_fotos(caso))
    db.delete(caso)
    db.commit()


def purgar_vencidos(db: Session, cfg: Settings) -> int:
    limite = ahora() - timedelta(hours=cfg.retencion_horas)
    vencidos = db.scalars(select(Caso).where(Caso.creado_en < limite)).all()
    for caso in vencidos:
        _borrar_archivos(cfg.directorio_fotos, _todas_las_fotos(caso))
        db.delete(caso)
    db.commit()
    return len(vencidos)


def _vencido(caso: Caso, cfg: Settings) -> bool:
    creado = caso.creado_en if caso.creado_en.tzinfo else caso.creado_en.replace(tzinfo=ahora().tzinfo)
    return creado < ahora() - timedelta(hours=cfg.retencion_horas)


def _borrar_archivos(directorio: Path, nombres: list[str]) -> None:
    for n in nombres:
        (directorio / n).unlink(missing_ok=True)
