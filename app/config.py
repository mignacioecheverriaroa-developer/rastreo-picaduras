"""Configuración centralizada. Todo se lee desde variables de entorno o un archivo .env."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=RAIZ_PROYECTO / ".env", env_prefix="RP_", extra="ignore")

    # IA (se usa la variable estándar del SDK de Anthropic)
    anthropic_api_key: str | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    modelo_ia: str = "claude-opus-5-5"
    timeout_ia_segundos: float = 120.0

    # Identificar un animal con Gemini (nivel gratuito de Google). Solo para fotos de animales: nunca recibe
    # fotos de lesiones ni síntomas. Se prueban los modelos en orden si uno no está disponible o se agota la cuota.
    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    modelos_gemini: str = "gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-3.8-flash"
    gemini_nivel_gratuito: bool = True  # en el nivel gratuito Google puede usar el contenido para mejorar productos

    # Plan con IA (suscripción mensual). Lo gratuito (reglas de síntomas, urgencia, fichas, emergencia) nunca se cobra.
    cobro_ia: bool = False  # True = el análisis de fotos con Claude exige suscripción vigente
    precio_mensual_clp: int = 1990
    limite_analisis_mes: int = 30  # uso justo por periodo
    dias_suscripcion: int = 30
    proveedor_pago: str = "simulado"  # "simulado" (pruebas) | "mercadopago" (pendiente: requiere cuenta del responsable)

    # Almacenamiento
    directorio_datos: Path = RAIZ_PROYECTO / "data"

    # Fotos
    max_fotos: int = 3
    max_mb_por_foto: int = 10
    lado_max_px: int = 1568  # tamaño recomendado para visión; más grande solo encarece

    # Privacidad: los casos se borran solos pasado este plazo
    retencion_horas: int = 72
    max_seguimientos: int = 2

    # Control de abuso y costos
    analisis_por_hora_por_ip: int = 10

    # Versión del texto de consentimiento que el usuario aceptó (se guarda en cada caso)
    version_consentimiento: str = "2026-11-v2"

    cors_origenes: list[str] = []

    # Producción: "produccion" exige clave de cifrado de fotos
    entorno: str = "desarrollo"
    clave_cifrado: str | None = None
    url_db_override: str | None = Field(default=None, validation_alias="RP_URL_DB")

    # Responsable del tratamiento (Ley 21.719, deber de información). Se muestran en las páginas legales.
    responsable_nombre: str = "[PENDIENTE: nombre o razón social]"
    responsable_rut: str = "[PENDIENTE: RUT]"
    responsable_domicilio: str = "[PENDIENTE: domicilio]"
    contacto_privacidad: str = "[PENDIENTE: correo de privacidad]"

    @property
    def directorio_fotos(self) -> Path:
        return self.directorio_datos / "fotos"

    @property
    def url_db(self) -> str:
        url = self.url_db_override or f"sqlite:///{self.directorio_datos / 'casos.db'}"
        # Los hostings entregan "postgres://..."; SQLAlchemy necesita el driver explícito
        for prefijo in ("postgres://", "postgresql://"):
            if url.startswith(prefijo):
                return "postgresql+psycopg://" + url[len(prefijo):]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
