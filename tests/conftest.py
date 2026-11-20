import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.analizador import AnalisisNoDisponible
from app.config import Settings
from app.main import create_app
from app.schemas import AnalisisIA


def analisis_ejemplo(**cambios) -> AnalisisIA:
    base = {
        "tipo_imagen": "lesion_piel", "calidad_imagen": "adecuada", "motivo_calidad": "Foto nítida.",
        "hallazgos_visuales": ["Pápula eritematosa de bordes difusos"],
        "signos_loxosceles": {"placa_livedoide": "ausente", "halo_palido_isquemico": "ausente",
                              "centro_violaceo_o_necrotico": "ausente", "ampolla_o_vesicula": "ausente",
                              "bordes_irregulares_con_eritema": "ausente", "edema_marcado": "ausente",
                              "punto_de_inoculacion": "presente", "comentario": "Sin signos de loxoscelismo."},
        "identificacion_animal": "",
        "causas_posibles": [{"causa": "mosquito", "probabilidad": "alta", "fundamento": "Pápula pruriginosa."}],
        "integracion_sintomas": "Picazón local apoya picadura de mosquito.",
        "urgencia": "consulta_medica", "razon_urgencia": "Lesión leve sin signos de alarma.",
        "primeros_cuidados": ["Aplica frío local envuelto en un paño."], "no_hacer": ["No te rasques."],
        "confianza": "media",
    }
    base.update(cambios)
    return AnalisisIA.model_validate(base)


def comparacion_ejemplo(**cambios):
    from app.schemas import ComparacionIA
    base = {"calidad_comparable": "si", "tamano": "igual", "color": "igual", "supera_marca": "no",
            "cambios": ["Sin cambios evidentes"],
            "signos_loxosceles": analisis_ejemplo().signos_loxosceles.model_dump(),
            "urgencia": "consulta_medica", "razon_urgencia": "Sin cambios.", "confianza": "media"}
    base.update(cambios)
    return ComparacionIA.model_validate(base)


def identificacion_ejemplo(**cambios):
    from app.schemas import IdentificacionIA
    base = {"tipo_imagen": "animal", "calidad_imagen": "adecuada", "motivo_calidad": "Foto nítida.",
            "rasgos_observados": ["Patas largas con bandas claras y oscuras", "Cuerpo pequeño gris con manchas"],
            "candidatos": [{"especie": "arana_tigre", "probabilidad": "alta",
                            "fundamento": "Patas anilladas muy largas y cuerpo gris moteado."}],
            "rincon_descartada": "si", "razon_rincon": "Las patas tienen bandas, la de rincón no.",
            "confianza": "media", "consejo_foto": ""}
    base.update(cambios)
    return IdentificacionIA.model_validate(base)


class AnalizadorFalso:
    def __init__(self, resultado: AnalisisIA | None = None, comparacion=None, identificacion=None):
        self.resultado = resultado
        self.comparacion = comparacion
        self.identificacion = identificacion
        self.llamadas = 0
        self.comparaciones = 0
        self.identificaciones = 0

    def identificar(self, foto):
        self.identificaciones += 1
        assert foto[:2] == b"\xff\xd8"  # JPEG normalizado
        if self.identificacion is None:
            raise AnalisisNoDisponible("simulado")
        return self.identificacion

    def comparar(self, antes, ahora, sintomas, entrada, horas):
        self.comparaciones += 1
        assert antes and ahora and all(f[:2] == b"\xff\xd8" for f in antes + ahora)
        if self.comparacion is None:
            raise AnalisisNoDisponible("simulado")
        return self.comparacion

    def analizar(self, fotos, sintomas):
        self.llamadas += 1
        assert fotos and all(f[:2] == b"\xff\xd8" for f in fotos)  # JPEG ya descifrado
        if self.resultado is None:
            raise AnalisisNoDisponible("simulado")
        return self.resultado


def jpeg(ancho=800, alto=600, exif=None) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (ancho, alto), (200, 120, 120))
    img.save(buf, format="JPEG", **({"exif": exif} if exif else {}))
    return buf.getvalue()


@pytest.fixture
def cfg(tmp_path) -> Settings:
    return Settings(directorio_datos=tmp_path, anthropic_api_key=None, gemini_api_key=None, analisis_por_hora_por_ip=5, cobro_ia=False)


@pytest.fixture
def analizador() -> AnalizadorFalso:
    return AnalizadorFalso(analisis_ejemplo())


@pytest.fixture
def client(cfg, analizador):
    with TestClient(create_app(cfg, analizador)) as c:
        yield c


SINTOMAS_LEVES = {"tiempo_desde": "1_6h", "zona": "brazo_mano", "edad": "18_64",
                  "sintomas": ["picazon_local"], "dolor": "leve"}
