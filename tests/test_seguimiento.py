"""Seguimiento de la lesión a las 12-24 h: compara, nunca baja la urgencia y respeta la privacidad."""
import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import SINTOMAS_LEVES, AnalizadorFalso, analisis_ejemplo, comparacion_ejemplo, jpeg
from tests.test_api import crear

ENTRADA = {"como_la_ve": "igual", "paso_marca": "no", "sintomas": []}


def preparar(cfg, analizador, sintomas=SINTOMAS_LEVES, ia="true"):
    c = TestClient(create_app(cfg, analizador))
    c.__enter__()
    caso = crear(c, fotos=None if ia == "true" else [], ia=ia).json()
    h = {"X-Caso-Token": caso["token"]}
    primero = c.post(f"/api/casos/{caso['id']}/analisis", json=sintomas, headers=h).json()
    return c, caso, h, primero


def seguir(c, caso, h, entrada=ENTRADA, con_foto=True):
    files = [("fotos", ("b.jpg", jpeg(), "image/jpeg"))] if con_foto else None
    return c.post(f"/api/casos/{caso['id']}/seguimiento", data={"datos": json.dumps(entrada)}, files=files, headers=h)


def test_la_urgencia_nunca_baja_aunque_mejore(cfg):
    a = AnalizadorFalso(analisis_ejemplo(urgencia="urgencia"), comparacion_ejemplo(tamano="disminuyo", color="aclaro"))
    c, caso, h, primero = preparar(cfg, a)
    assert primero["urgencia"] == "urgencia"
    r = seguir(c, caso, h, {**ENTRADA, "como_la_ve": "mejor"})
    assert r.status_code == 200, r.text
    assert r.json()["urgencia"] == "urgencia" and a.comparaciones == 1
    assert r.json()["seguimiento"]["tamano"] == "Disminuyó"


def test_si_crece_o_se_oscurece_sube_a_urgencia(cfg):
    c, caso, h, primero = preparar(cfg, AnalizadorFalso(analisis_ejemplo(), comparacion_ejemplo(color="oscurecio")))
    assert primero["urgencia"] == "consulta_medica"
    assert seguir(c, caso, h).json()["urgencia"] == "urgencia"


def test_pasar_la_marca_de_lapiz_es_urgencia_aun_sin_ia(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo()), ia="false")
    r = seguir(c, caso, h, {**ENTRADA, "paso_marca": "si"}, con_foto=False)
    assert r.status_code == 200, r.text
    assert r.json()["urgencia"] == "urgencia"
    assert any("marca de lápiz" in m["texto"] for m in r.json()["motivos"])


def test_sin_consentimiento_ia_no_se_reciben_fotos_de_seguimiento(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo()), ia="false")
    assert seguir(c, caso, h).status_code == 400


def test_maximo_de_seguimientos_y_orden(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo(), comparacion_ejemplo()))
    assert seguir(c, caso, h).status_code == 200
    assert seguir(c, caso, h).status_code == 200
    assert seguir(c, caso, h).status_code == 409
    estado = c.get(f"/api/casos/{caso['id']}", headers=h).json()
    assert estado["seguimientos_realizados"] == 2 and estado["puede_seguimiento"] is False


def test_no_se_puede_seguir_antes_del_primer_analisis(cfg):
    c = TestClient(create_app(cfg, AnalizadorFalso(analisis_ejemplo())))
    c.__enter__()
    caso = crear(c).json()
    assert seguir(c, caso, {"X-Caso-Token": caso["token"]}).status_code == 409


def test_foto_inicial_solo_con_token(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo()))
    r = c.get(f"/api/casos/{caso['id']}/fotos/0", headers=h)
    assert r.status_code == 200 and r.content[:2] == b"\xff\xd8"
    assert c.get(f"/api/casos/{caso['id']}/fotos/0").status_code == 404
    assert c.get(f"/api/casos/{caso['id']}/fotos/5", headers=h).status_code == 404


def test_exportar_y_borrar_incluyen_fotos_de_seguimiento(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo(), comparacion_ejemplo()))
    seguir(c, caso, h)
    exp = c.get(f"/api/casos/{caso['id']}/exportar", headers=h).json()["caso"]
    assert len(exp["seguimientos"]) == 1 and len(exp["seguimientos"][0]["fotos"]) == 1
    assert len(list(cfg.directorio_fotos.iterdir())) == 2
    assert c.delete(f"/api/casos/{caso['id']}", headers=h).status_code == 204
    assert list(cfg.directorio_fotos.iterdir()) == []


def test_si_la_comparacion_falla_igual_hay_resultado(cfg):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo(), comparacion=None))
    r = seguir(c, caso, h).json()
    assert r["urgencia"] == "consulta_24h" and r["concluyente"] is False


@pytest.mark.parametrize("datos", ['{"como_la_ve": "fatal", "paso_marca": "no"}', "no-es-json",
                                   '{"como_la_ve": "igual", "paso_marca": "no", "sintomas": ["inventado"]}'])
def test_datos_de_seguimiento_invalidos(cfg, datos):
    c, caso, h, _ = preparar(cfg, AnalizadorFalso(analisis_ejemplo()))
    r = c.post(f"/api/casos/{caso['id']}/seguimiento", data={"datos": datos}, headers=h)
    assert r.status_code == 422
