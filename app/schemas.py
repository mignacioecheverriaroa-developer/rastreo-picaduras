"""Modelos de entrada/salida (Pydantic). Los valores permitidos salen de catalogo.py."""
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app import catalogo
from app.especies import ESPECIES_POR_ID


class Urgencia(str, Enum):
    """Siempre hay derivación médica: el nivel más bajo igual recomienda consultar."""
    CONSULTA_MEDICA = "consulta_medica"
    CONSULTA_24H = "consulta_24h"
    URGENCIA = "urgencia"
    EMERGENCIA = "emergencia"

    @property
    def rango(self) -> int:
        return list(Urgencia).index(self)


def mayor_urgencia(*niveles: Urgencia) -> Urgencia:
    return max(niveles, key=lambda u: u.rango)


def _en_catalogo(valor: str, opciones: dict, campo: str) -> str:
    if valor not in opciones:
        raise ValueError(f"{campo}: valor no permitido")
    return valor


class Sintomas(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tiempo_desde: str
    animal_visto: str = "no_vio"
    zona: str
    cantidad: str = "una"
    dolor: str = "ninguno"
    dolor_aumenta: bool = False
    sintomas: list[str] = Field(default_factory=list, max_length=len(catalogo.SINTOMAS))
    edad: str
    embarazo: bool = False
    region: str | None = None
    notas: str = Field(default="", max_length=300)

    @field_validator("tiempo_desde")
    @classmethod
    def _tiempo(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.TIEMPO_DESDE, "tiempo_desde")

    @field_validator("animal_visto")
    @classmethod
    def _animal(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.ANIMAL_VISTO, "animal_visto")

    @field_validator("zona")
    @classmethod
    def _zona(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.ZONAS, "zona")

    @field_validator("cantidad")
    @classmethod
    def _cantidad(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.CANTIDAD, "cantidad")

    @field_validator("dolor")
    @classmethod
    def _dolor(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.DOLOR, "dolor")

    @field_validator("edad")
    @classmethod
    def _edad(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.EDAD, "edad")

    @field_validator("region")
    @classmethod
    def _region(cls, v: str | None) -> str | None:
        return None if v is None else _en_catalogo(v, catalogo.REGIONES, "region")

    @field_validator("sintomas")
    @classmethod
    def _sintomas(cls, v: list[str]) -> list[str]:
        for s in v:
            _en_catalogo(s, catalogo.SINTOMAS, "sintomas")
        return sorted(set(v))

    @field_validator("notas")
    @classmethod
    def _notas(cls, v: str) -> str:
        # Normaliza espacios y quita < > para que no se puedan cerrar los delimitadores del prompt
        return " ".join(v.replace("<", " ").replace(">", " ").split())


# ---------- Salida estructurada de la IA (debe coincidir con prompts.esquema_analisis) ----------

Presencia = Literal["presente", "ausente", "no_evaluable"]


class SignosLoxosceles(BaseModel):
    placa_livedoide: Presencia
    halo_palido_isquemico: Presencia
    centro_violaceo_o_necrotico: Presencia
    ampolla_o_vesicula: Presencia
    bordes_irregulares_con_eritema: Presencia
    edema_marcado: Presencia
    punto_de_inoculacion: Presencia
    comentario: str


class CausaPosible(BaseModel):
    causa: str
    probabilidad: Literal["alta", "media", "baja"]
    fundamento: str

    @field_validator("causa")
    @classmethod
    def _causa(cls, v: str) -> str:
        return _en_catalogo(v, catalogo.CAUSAS_POR_ID, "causa")


class AnalisisIA(BaseModel):
    tipo_imagen: Literal["lesion_piel", "animal", "lesion_y_animal", "no_valida"]
    calidad_imagen: Literal["adecuada", "limitada", "insuficiente"]
    motivo_calidad: str
    hallazgos_visuales: list[str]
    signos_loxosceles: SignosLoxosceles
    identificacion_animal: str
    causas_posibles: list[CausaPosible]
    integracion_sintomas: str
    urgencia: Urgencia
    razon_urgencia: str
    primeros_cuidados: list[str]
    no_hacer: list[str]
    confianza: Literal["baja", "media", "alta"]


class ComparacionIA(BaseModel):
    """Salida estructurada del seguimiento: compara la primera revisión con la foto nueva."""
    calidad_comparable: Literal["si", "parcial", "no"]
    tamano: Literal["crecio", "igual", "disminuyo", "no_evaluable"]
    color: Literal["oscurecio", "igual", "aclaro", "no_evaluable"]
    supera_marca: Literal["si", "no", "no_visible"]
    cambios: list[str]
    signos_loxosceles: SignosLoxosceles
    urgencia: Urgencia
    razon_urgencia: str
    confianza: Literal["baja", "media", "alta"]


class SeguimientoEntrada(BaseModel):
    """Lo que el usuario cuenta en el control de 12 a 24 h."""
    model_config = ConfigDict(extra="forbid")

    como_la_ve: Literal["peor", "igual", "mejor", "no_se"]
    paso_marca: Literal["si", "no", "no_marque"]
    sintomas: list[str] = Field(default_factory=list, max_length=len(catalogo.SINTOMAS))

    @field_validator("sintomas")
    @classmethod
    def _sintomas(cls, v: list[str]) -> list[str]:
        for s in v:
            _en_catalogo(s, catalogo.SINTOMAS, "sintomas")
        return sorted(set(v))


# ---------- Respuestas de la API ----------

class Motivo(BaseModel):
    urgencia: Urgencia
    texto: str
    origen: Literal["sintomas", "imagen", "seguridad"]


class Resultado(BaseModel):
    urgencia: Urgencia
    titulo: str
    accion: str
    motivos: list[Motivo]
    analisis_ia_disponible: bool
    ia_autorizada: bool = True
    ia_requiere_suscripcion: bool = False  # la persona autorizó la IA, pero el análisis de fotos es del Plan con IA
    concluyente: bool
    hallazgos_visuales: list[str] = []
    signos_loxosceles: SignosLoxosceles | None = None
    identificacion_animal: str = ""
    causas_posibles: list[dict] = []
    primeros_cuidados: list[str]
    no_hacer: list[str]
    contactos: list[dict]
    fuentes: list[dict] = []
    seguimiento: dict | None = None  # comparación con la primera revisión, si es un control
    aviso: str


class CasoCreado(BaseModel):
    id: str
    token: str
    expira_en_horas: int


class EstadoCaso(BaseModel):
    id: str
    estado: str
    resultado: Resultado | None
    ultimo_resultado: Resultado | None = None
    horas_desde_creacion: float = 0
    seguimientos_realizados: int = 0
    puede_seguimiento: bool = False
    tiene_fotos: bool = False
    consentimiento_ia: bool = False


# ------------------------------------------------------------------ Identificar un animal

class CandidatoEspecie(BaseModel):
    especie: str
    probabilidad: Literal["alta", "media", "baja"]
    fundamento: str

    @field_validator("especie")
    @classmethod
    def _especie(cls, v: str) -> str:
        return _en_catalogo(v, ESPECIES_POR_ID, "especie")


class IdentificacionIA(BaseModel):
    """Salida estructurada de la identificación de un animal en una foto (sin datos de salud)."""
    tipo_imagen: Literal["animal", "lesion_piel", "otro", "no_valida"]
    calidad_imagen: Literal["adecuada", "limitada", "insuficiente"]
    motivo_calidad: str
    rasgos_observados: list[str]
    candidatos: list[CandidatoEspecie]
    rincon_descartada: Literal["si", "no", "no_aplica"]
    razon_rincon: str
    confianza: Literal["baja", "media", "alta"]
    consejo_foto: str


class ResultadoIdentificacion(BaseModel):
    estado: Literal["identificado", "no_concluyente", "es_lesion", "no_valida", "sin_ia", "requiere_suscripcion"]
    titulo: str
    mensaje: str
    principal: dict | None = None
    otras: list[dict] = Field(default_factory=list)
    alertas: list[dict] = Field(default_factory=list)
    rasgos_observados: list[str] = Field(default_factory=list)
    probabilidad: str | None = None
    confianza: str | None = None
    consejo_foto: str = ""
    aviso: str
