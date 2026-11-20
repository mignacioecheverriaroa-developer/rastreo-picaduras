"""Persistencia. Se guarda lo mínimo necesario: sin nombre, RUT, correo ni IP del usuario."""
from collections.abc import Iterator
from datetime import datetime, timezone

from fastapi import Request
from sqlalchemy import JSON, Boolean, DateTime, Integer, String, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


def ahora() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Caso(Base):
    __tablename__ = "casos"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)  # uuid aleatorio: no enumerable
    token_hash: Mapped[str] = mapped_column(String(64))  # solo el hash del token de acceso
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora, index=True)
    version_consentimiento: Mapped[str] = mapped_column(String(32))
    consentimiento_ia: Mapped[bool] = mapped_column(Boolean, default=False)  # consentimiento separado y opcional
    bloqueado: Mapped[bool] = mapped_column(Boolean, default=False)  # bloqueo temporal a solicitud del titular
    estado: Mapped[str] = mapped_column(String(20), default="esperando_sintomas")  # → analizado
    fotos: Mapped[list[str]] = mapped_column(JSON)
    sintomas: Mapped[dict | None] = mapped_column(JSON, default=None)
    resultado: Mapped[dict | None] = mapped_column(JSON, default=None)
    seguimientos: Mapped[list | None] = mapped_column(JSON, default=list)  # controles a las 12-24 h


class Suscripcion(Base):
    """Plan con IA. Anónima a propósito: no guarda nombre, correo ni RUT, y NO se vincula con ningún caso de salud."""
    __tablename__ = "suscripciones"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), index=True)  # el código lo guarda solo el teléfono
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")  # pendiente | activa | cancelada
    monto_clp: Mapped[int] = mapped_column(Integer)
    proveedor: Mapped[str] = mapped_column(String(20))
    referencia_pago: Mapped[str | None] = mapped_column(String(64), default=None)  # id del pago en el proveedor
    periodo_inicio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    activa_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    usos_periodo: Mapped[int] = mapped_column(Integer, default=0)


class BaseDatos:
    def __init__(self, url: str):
        es_sqlite = url.startswith("sqlite")
        self.engine = create_engine(url, connect_args={"check_same_thread": False} if es_sqlite else {},
                                    pool_pre_ping=not es_sqlite)
        if es_sqlite:
            @event.listens_for(self.engine, "connect")
            def _pragmas(conexion, _):  # escrituras concurrentes más seguras en SQLite
                conexion.execute("PRAGMA journal_mode=WAL")

        self.sesiones = sessionmaker(bind=self.engine, expire_on_commit=False)
        Base.metadata.create_all(self.engine)


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.db.sesiones() as sesion:
        yield sesion
