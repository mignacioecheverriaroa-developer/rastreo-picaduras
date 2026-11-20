"""Punto de entrada: `uvicorn app.main:app`."""
import logging
import mimetypes
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import servicios
from app.analizador import Analizador, AnalizadorDeshabilitado, crear_analizador
from app.identificador_gemini import IdentificadorGemini
from app.pagos import crear_proveedor
from app.cifrado import Cifrador
from app.api import router
from app.config import RAIZ_PROYECTO, Settings, get_settings
from app.db import BaseDatos
from app.limitador import LimitadorPorVentana

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("rastreo")
mimetypes.add_type("application/manifest+json", ".webmanifest")

CABECERAS_SEGURIDAD = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' blob: data:; style-src 'self'; "
                               "script-src 'self'; frame-ancestors 'none'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), microphone=()",
    "Cache-Control": "no-store",
}


PROVEEDOR_ANTHROPIC = "Anthropic, PBC (Estados Unidos)"
PROVEEDOR_GOOGLE = "Google LLC, API de Gemini (Estados Unidos)"


def elegir_identificador(cfg: Settings, analizador, identificador=None) -> tuple[object, dict | None]:
    """Quién identifica animales: Gemini si hay clave (gratis), si no el mismo analizador de Claude."""
    if identificador is not None:
        return identificador, {"nombre": PROVEEDOR_ANTHROPIC, "mejora_productos": False}
    if cfg.gemini_api_key:
        modelos = [m.strip() for m in cfg.modelos_gemini.split(",") if m.strip()]
        return (IdentificadorGemini(cfg.gemini_api_key, modelos, cfg.timeout_ia_segundos),
                {"nombre": PROVEEDOR_GOOGLE, "mejora_productos": cfg.gemini_nivel_gratuito})
    if isinstance(analizador, AnalizadorDeshabilitado):
        return analizador, None
    return analizador, {"nombre": PROVEEDOR_ANTHROPIC, "mejora_productos": False}


def create_app(cfg: Settings | None = None, analizador: Analizador | None = None, identificador=None) -> FastAPI:
    cfg = cfg or get_settings()

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI):
        cfg.directorio_fotos.mkdir(parents=True, exist_ok=True)
        if cfg.entorno == "produccion" and not cfg.clave_cifrado:
            raise RuntimeError("En producción RP_CLAVE_CIFRADO es obligatoria (fotos = datos sensibles de salud). "
                               "Genera una con: python -m app.cifrado")
        if not cfg.clave_cifrado:
            log.warning("Fotos SIN cifrar en reposo: solo aceptable en desarrollo.")
        app.state.cifrador = Cifrador(cfg.clave_cifrado)
        app.state.cfg = cfg
        app.state.db = BaseDatos(cfg.url_db)
        app.state.analizador = analizador or crear_analizador(
            cfg.anthropic_api_key, cfg.modelo_ia, cfg.timeout_ia_segundos)
        app.state.identificador, app.state.proveedor_identificacion = elegir_identificador(
            cfg, app.state.analizador, identificador)
        app.state.proveedor_pago = crear_proveedor(cfg)
        if app.state.proveedor_identificacion:
            # Gemini (gratis para ti) no se cobra; con Claude la identificación también es del Plan con IA
            app.state.proveedor_identificacion["requiere_plan"] = (
                cfg.cobro_ia and app.state.proveedor_identificacion["nombre"] != PROVEEDOR_GOOGLE)
        if app.state.proveedor_identificacion:
            log.info("Identificar un animal: %s", app.state.proveedor_identificacion["nombre"])
        app.state.limitador = LimitadorPorVentana(cfg.analisis_por_hora_por_ip)
        with app.state.db.sesiones() as s:
            servicios.purgar_vencidos(s, cfg)
        yield

    app = FastAPI(title="Rastreo de Picaduras", version="1.0.0", lifespan=ciclo_de_vida,
                  docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")

    if cfg.cors_origenes:
        app.add_middleware(CORSMiddleware, allow_origins=cfg.cors_origenes,
                           allow_methods=["GET", "POST", "DELETE"], allow_headers=["X-Caso-Token", "X-Suscripcion", "Content-Type"])

    @app.middleware("http")
    async def cabeceras(request: Request, call_next):
        respuesta = await call_next(request)
        if not request.url.path.startswith("/api/docs"):
            respuesta.headers.update(CABECERAS_SEGURIDAD)
            if cfg.entorno == "produccion":  # el navegador solo la respeta si la página llegó por HTTPS
                respuesta.headers["Strict-Transport-Security"] = "max-age=31536000"
        return respuesta

    @app.middleware("http")
    async def purga_periodica(request: Request, call_next):
        """Borra casos vencidos como máximo una vez por hora, sin depender de un cron externo."""
        if request.method == "POST" and time.monotonic() - getattr(app.state, "ultima_purga", 0) > 3600:
            app.state.ultima_purga = time.monotonic()
            with app.state.db.sesiones() as s:
                servicios.purgar_vencidos(s, cfg)
        return await call_next(request)

    app.include_router(router)
    app.mount("/", StaticFiles(directory=RAIZ_PROYECTO / "static", html=True), name="static")
    return app


app = create_app()
