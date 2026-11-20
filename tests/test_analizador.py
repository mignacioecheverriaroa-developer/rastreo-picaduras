from types import SimpleNamespace

import pytest

from app.analizador import AnalisisNoDisponible, AnalizadorClaude
from app.schemas import Sintomas
from tests.conftest import SINTOMAS_LEVES, analisis_ejemplo, jpeg


class ClienteFalso:
    def __init__(self, texto: str, stop_reason: str = "end_turn"):
        self.peticion = None
        self._resp = SimpleNamespace(stop_reason=stop_reason, content=[
            SimpleNamespace(type="thinking", thinking="..."), SimpleNamespace(type="text", text=texto)])
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.peticion = kwargs
        return self._resp


@pytest.fixture
def foto():
    return jpeg()


def test_envia_imagen_antes_que_texto_y_pide_salida_estructurada(foto):
    cliente = ClienteFalso(analisis_ejemplo().model_dump_json())
    a = AnalizadorClaude("k", "claude-opus-5-5", 30, cliente=cliente)
    resultado = a.analizar([foto], Sintomas(**SINTOMAS_LEVES))

    assert resultado.causas_posibles[0].causa == "mosquito"
    contenido = cliente.peticion["messages"][0]["content"]
    assert contenido[0]["type"] == "image" and contenido[-1]["type"] == "text"
    assert cliente.peticion["output_config"]["format"]["type"] == "json_schema"
    assert "araña de rincón" in cliente.peticion["system"][0]["text"].lower()


@pytest.mark.parametrize("texto,stop", [("{}", "end_turn"), ("", "refusal"), ("{", "max_tokens")])
def test_respuestas_no_validas_se_reportan_como_no_disponible(foto, texto, stop):
    a = AnalizadorClaude("k", "m", 30, cliente=ClienteFalso(texto, stop))
    with pytest.raises(AnalisisNoDisponible):
        a.analizar([foto], Sintomas(**SINTOMAS_LEVES))


def test_comparar_envia_fotos_antes_y_ahora(foto):
    from app.schemas import SeguimientoEntrada
    from tests.conftest import comparacion_ejemplo
    cliente = ClienteFalso(comparacion_ejemplo(tamano="crecio").model_dump_json())
    a = AnalizadorClaude("k", "m", 30, cliente=cliente)
    r = a.comparar([foto], [foto, foto], Sintomas(**SINTOMAS_LEVES),
                   SeguimientoEntrada(como_la_ve="peor", paso_marca="si"), 14.0)
    assert r.tamano == "crecio"
    contenido = cliente.peticion["messages"][0]["content"]
    assert [b["type"] for b in contenido] == ["image", "image", "image", "text"]
    assert "PRIMERA" in contenido[-1]["text"] and "Modo seguimiento" in cliente.peticion["system"][0]["text"]


def test_identificar_envia_una_foto_con_su_prompt_y_esquema(foto):
    from tests.conftest import identificacion_ejemplo
    cliente = ClienteFalso(identificacion_ejemplo().model_dump_json())
    a = AnalizadorClaude("k", "m", 30, cliente=cliente)
    r = a.identificar(foto)
    assert r.candidatos[0].especie == "arana_tigre"
    contenido = cliente.peticion["messages"][0]["content"]
    assert [b["type"] for b in contenido] == ["image", "text"]
    assert "módulo de identificación" in cliente.peticion["system"][0]["text"]
    props = cliente.peticion["output_config"]["format"]["schema"]["properties"]
    assert "rincon_descartada" in props
