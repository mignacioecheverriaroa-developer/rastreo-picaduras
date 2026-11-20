"""Identificación con Gemini (nivel gratuito): formato de la petición, cambio de modelo y errores."""
import json

import httpx
import pytest

from app.analizador import AnalisisNoDisponible, AnalizadorDeshabilitado
from app.identificador_gemini import IdentificadorGemini
from app.main import PROVEEDOR_GOOGLE, elegir_identificador
from tests.conftest import identificacion_ejemplo, jpeg


def respuesta_ok(ident=None, finish="STOP"):
    texto = (ident or identificacion_ejemplo()).model_dump_json()
    return {"candidates": [{"finishReason": finish, "content": {"parts": [{"text": texto}]}}]}


def cliente(respuestas: dict, peticiones: list):
    def manejar(req: httpx.Request):
        peticiones.append(req)
        modelo = req.url.path.split("/")[-1].split(":")[0]
        codigo, cuerpo = respuestas[modelo]
        return httpx.Response(codigo, json=cuerpo)
    return httpx.Client(transport=httpx.MockTransport(manejar), headers={"x-goog-api-key": "k"})


def test_peticion_con_imagen_esquema_y_prompt():
    pet = []
    g = IdentificadorGemini("k", ["m1"], 10, cliente({"m1": (200, respuesta_ok())}, pet))
    r = g.identificar(jpeg())
    assert r.candidatos[0].especie == "arana_tigre"
    cuerpo = json.loads(pet[0].content)
    partes = cuerpo["contents"][0]["parts"]
    assert partes[0]["inlineData"]["mimeType"] == "image/jpeg" and "text" in partes[1]
    assert "módulo de identificación" in cuerpo["systemInstruction"]["parts"][0]["text"]
    esquema = cuerpo["generationConfig"]["responseJsonSchema"]
    assert "additionalProperties" not in json.dumps(esquema)
    assert "rincon_descartada" in esquema["properties"]
    assert pet[0].headers["x-goog-api-key"] == "k"
    assert "key=" not in str(pet[0].url)  # la clave nunca va en la URL


def test_si_un_modelo_se_agota_prueba_el_siguiente():
    pet = []
    g = IdentificadorGemini("k", ["agotado", "noexiste", "bueno"], 10, cliente(
        {"agotado": (429, {}), "noexiste": (404, {}), "bueno": (200, respuesta_ok())}, pet))
    assert g.identificar(jpeg()).confianza == "media"
    assert [p.url.path.split("/")[-1] for p in pet] == ["agotado:generateContent", "noexiste:generateContent",
                                                         "bueno:generateContent"]


@pytest.mark.parametrize("respuestas", [
    {"m1": (429, {})},
    {"m1": (400, {"error": "x"})},
    {"m1": (200, {"promptFeedback": {"blockReason": "SAFETY"}})},
    {"m1": (200, respuesta_ok(finish="SAFETY"))},
    {"m1": (200, {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "{}"}]}}]})},
])
def test_errores_se_reportan_como_no_disponible(respuestas):
    g = IdentificadorGemini("k", ["m1"], 10, cliente(respuestas, []))
    with pytest.raises(AnalisisNoDisponible):
        g.identificar(jpeg())


def test_eleccion_de_proveedor(cfg):
    deshabilitado = AnalizadorDeshabilitado()
    assert elegir_identificador(cfg, deshabilitado) == (deshabilitado, None)
    cfg_g = cfg.model_copy(update={"gemini_api_key": "k"})
    ident, info = elegir_identificador(cfg_g, deshabilitado)
    assert isinstance(ident, IdentificadorGemini) and info == {"nombre": PROVEEDOR_GOOGLE, "mejora_productos": True}


def test_catalogo_informa_el_proveedor(client):
    info = client.get("/api/catalogo").json()["identificacion"]
    assert info and info["mejora_productos"] is False


def test_las_lesiones_nunca_van_a_gemini(cfg):
    """Con clave de Gemini y sin clave de Anthropic, el análisis de lesiones queda sin IA (no usa Gemini)."""
    from fastapi.testclient import TestClient
    from app.main import create_app
    cfg_g = cfg.model_copy(update={"gemini_api_key": "k"})
    with TestClient(create_app(cfg_g)) as c:
        assert isinstance(c.app.state.analizador, AnalizadorDeshabilitado)
        assert isinstance(c.app.state.identificador, IdentificadorGemini)
        assert c.get("/api/salud").json()["analisis_ia"] is False
        assert c.get("/api/legal").json()["proveedor_identificacion"] == PROVEEDOR_GOOGLE
