"""Plan con IA: suscripción mensual anónima que habilita el análisis de fotos con Claude.

Reglas: lo que salva vidas no se cobra (la urgencia por síntomas, el botón de urgencias, las fichas y la pantalla de
emergencia funcionan siempre); el cupo solo se descuenta cuando la IA efectivamente entregó un análisis.
"""
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import Suscripcion, ahora


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _utc(d: datetime | None) -> datetime | None:
    if d is None:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)  # SQLite devuelve fechas sin zona


def crear(db: Session, cfg: Settings, proveedor: str) -> tuple[Suscripcion, str]:
    token = secrets.token_urlsafe(24)
    sus = Suscripcion(id=uuid.uuid4().hex, token_hash=_hash(token), monto_clp=cfg.precio_mensual_clp,
                      proveedor=proveedor)
    db.add(sus)
    db.commit()
    return sus, token


def por_token(db: Session, token: str | None) -> Suscripcion | None:
    if not token or len(token) > 100:
        return None
    sus = db.scalars(select(Suscripcion).where(Suscripcion.token_hash == _hash(token))).first()
    if sus and hmac.compare_digest(sus.token_hash, _hash(token)):
        return sus
    return None


def vigente(sus: Suscripcion | None, momento: datetime | None = None) -> bool:
    if sus is None or sus.estado not in ("activa", "cancelada"):
        return False  # una cancelada sigue vigente hasta el fin del periodo pagado
    hasta = _utc(sus.activa_hasta)
    return hasta is not None and hasta > (momento or ahora())


def con_cupo(sus: Suscripcion | None, cfg: Settings) -> bool:
    return vigente(sus) and sus.usos_periodo < cfg.limite_analisis_mes


def activar(db: Session, cfg: Settings, sus: Suscripcion, referencia: str) -> Suscripcion:
    """Registra un pago confirmado: inicia un periodo nuevo o extiende el vigente."""
    momento = ahora()
    base = _utc(sus.activa_hasta) if vigente(sus, momento) else momento
    if not vigente(sus, momento):
        sus.periodo_inicio, sus.usos_periodo = momento, 0
    sus.activa_hasta = base + timedelta(days=cfg.dias_suscripcion)
    sus.estado, sus.referencia_pago = "activa", referencia[:64]
    db.commit()
    return sus


def consumir(db: Session, sus: Suscripcion) -> None:
    sus.usos_periodo += 1
    db.commit()


def cancelar(db: Session, sus: Suscripcion) -> Suscripcion:
    if sus.estado == "activa":
        sus.estado = "cancelada"
    elif sus.estado == "pendiente":
        db.delete(sus)  # nunca se pagó: no hay nada que conservar
    db.commit()
    return sus


def estado_publico(sus: Suscripcion, cfg: Settings) -> dict:
    hasta = _utc(sus.activa_hasta)
    return {"estado": sus.estado if sus.estado != "activa" or vigente(sus) else "vencida",
            "vigente": vigente(sus), "activa_hasta": hasta.isoformat() if hasta else None,
            "usos_periodo": sus.usos_periodo, "limite": cfg.limite_analisis_mes,
            "renueva": sus.estado == "activa", "precio_clp": sus.monto_clp}
