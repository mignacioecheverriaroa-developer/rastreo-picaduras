"""Ley 21.719: consentimiento separado para la IA, minimización, acceso/portabilidad, supresión y cifrado."""
import base64

import pytest
from fastapi.testclient import TestClient

from app.cifrado import Cifrador, generar_clave
from app.config import Settings
from app.main import create_app
from tests.conftest import SINTOMAS_LEVES, AnalizadorFalso, analisis_ejemplo, jpeg
from tests.test_api import crear


def test_sin_consentimiento_ia_no_se_reciben_fotos(client, cfg):
    assert crear(client, ia="false").status_code == 400
    assert list(cfg.directorio_fotos.iterdir()) == []


def test_sin_consentimiento_ia_se_orienta_solo_con_sintomas(client, analizador):
    r = crear(client, fotos=[], ia="false")
    assert r.status_code == 201, r.text
    caso = r.json()
    res = client.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                      headers={"X-Caso-Token": caso["token"]}).json()
    assert analizador.llamadas == 0
    assert res["ia_autorizada"] is False and res["urgencia"] == "consulta_24h"
    assert any("Elegiste no usar" in m["texto"] for m in res["motivos"])


def test_exportar_entrega_todos_los_datos(client):
    caso = crear(client).json()
    h = {"X-Caso-Token": caso["token"]}
    client.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h)
    r = client.get(f"/api/casos/{caso['id']}/exportar", headers=h)
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    datos = r.json()["caso"]
    assert datos["consentimiento"]["analisis_con_ia"] is True
    assert datos["sintomas"]["zona"] == "brazo_mano" and datos["resultado"]["urgencia"]
    assert base64.b64decode(datos["fotos"][0]["base64"])[:2] == b"\xff\xd8"
    assert client.get(f"/api/casos/{caso['id']}/exportar").status_code == 404  # sin token


@pytest.fixture
def cfg_cifrado(tmp_path):
    return Settings(directorio_datos=tmp_path, clave_cifrado=generar_clave(), cobro_ia=False)


def test_fotos_cifradas_en_reposo(cfg_cifrado):
    analizador = AnalizadorFalso(analisis_ejemplo())
    with TestClient(create_app(cfg_cifrado, analizador)) as c:
        caso = crear(c).json()
        archivo = next(cfg_cifrado.directorio_fotos.iterdir())
        assert archivo.suffix == ".enc" and archivo.read_bytes()[:2] != b"\xff\xd8"
        h = {"X-Caso-Token": caso["token"]}
        assert c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h).status_code == 200
        assert analizador.llamadas == 1  # la IA recibió la foto descifrada
        exportada = c.get(f"/api/casos/{caso['id']}/exportar", headers=h).json()["caso"]["fotos"][0]["base64"]
        assert base64.b64decode(exportada)[:2] == b"\xff\xd8"


def test_produccion_exige_clave_de_cifrado(tmp_path):
    cfg = Settings(directorio_datos=tmp_path, entorno="produccion", clave_cifrado=None)
    with pytest.raises(RuntimeError, match="RP_CLAVE_CIFRADO"):
        with TestClient(create_app(cfg, AnalizadorFalso())):
            pass


def test_cifrador_rechaza_clave_distinta():
    datos = Cifrador(generar_clave()).cifrar(jpeg())
    from app.cifrado import ErrorCifrado
    with pytest.raises(ErrorCifrado):
        Cifrador(generar_clave()).descifrar(datos)


def test_endpoint_legal(client):
    d = client.get("/api/legal").json()
    assert {"responsable", "retencion_horas", "proveedor_ia"} <= d.keys()
