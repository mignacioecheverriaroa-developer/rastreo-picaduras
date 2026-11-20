"""Plan con IA: lo gratuito nunca se cobra, la IA de fotos exige plan vigente y el cupo se descuenta solo si hubo IA."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app import suscripciones
from app.db import Suscripcion, ahora
from app.main import create_app
from app.pagos import ConfiguracionPagoInvalida, crear_proveedor
from app.schemas import Urgencia
from tests.conftest import SINTOMAS_LEVES, AnalizadorFalso, analisis_ejemplo, identificacion_ejemplo, jpeg


@pytest.fixture
def cfg_cobro(cfg):
    return cfg.model_copy(update={"cobro_ia": True, "limite_analisis_mes": 2, "analisis_por_hora_por_ip": 50})


def _cliente(cfg, analizador=None):
    return TestClient(create_app(cfg, analizador or AnalizadorFalso(analisis_ejemplo())))


def _caso(c, plan=None):
    r = c.post("/api/casos", data={"consentimiento": "true", "consentimiento_ia": "true"},
               files=[("fotos", ("a.jpg", jpeg(), "image/jpeg"))])
    assert r.status_code == 201, r.text
    caso = r.json()
    h = {"X-Caso-Token": caso["token"]}
    if plan:
        h["X-Suscripcion"] = plan
    return caso, h


def _plan_activo(c):
    plan = c.post("/api/suscripcion").json()["codigo"]
    assert c.post("/api/pagos/simulado/confirmar", headers={"X-Suscripcion": plan}).status_code == 200
    return plan


def test_sin_cobro_la_ia_funciona_como_antes(cfg):
    with _cliente(cfg) as c:
        caso, h = _caso(c)
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h).json()
        assert r["analisis_ia_disponible"] and not r["ia_requiere_suscripcion"]
        assert c.get("/api/catalogo").json()["plan_ia"]["activo"] is False
        assert c.post("/api/suscripcion").status_code == 404


def test_sin_plan_igual_hay_orientacion_por_sintomas(cfg_cobro):
    a = AnalizadorFalso(analisis_ejemplo())
    with _cliente(cfg_cobro, a) as c:
        caso, h = _caso(c)
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h)
    assert r.status_code == 200
    r = r.json()
    assert a.llamadas == 0  # no se gasta IA sin plan
    assert r["ia_requiere_suscripcion"] and not r["analisis_ia_disponible"]
    assert Urgencia(r["urgencia"]).rango >= Urgencia.CONSULTA_24H.rango  # piso prudente igual que sin IA
    assert any("Plan con IA" in m["texto"] for m in r["motivos"])


def test_emergencia_por_sintomas_no_depende_del_plan(cfg_cobro):
    graves = {**SINTOMAS_LEVES, "sintomas": ["dificultad_respirar"]}
    with _cliente(cfg_cobro) as c:
        caso, h = _caso(c)
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=graves, headers=h).json()
    assert r["urgencia"] == "emergencia"


def test_con_plan_vigente_usa_ia_y_descuenta_cupo(cfg_cobro):
    a = AnalizadorFalso(analisis_ejemplo())
    with _cliente(cfg_cobro, a) as c:
        plan = _plan_activo(c)
        caso, h = _caso(c, plan)
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h).json()
        assert r["analisis_ia_disponible"] and not r["ia_requiere_suscripcion"]
        estado = c.get("/api/suscripcion", headers={"X-Suscripcion": plan}).json()
    assert a.llamadas == 1
    assert estado["vigente"] and estado["usos_periodo"] == 1 and estado["limite"] == 2


def test_no_descuenta_si_la_ia_falla(cfg_cobro):
    with _cliente(cfg_cobro, AnalizadorFalso(None)) as c:
        plan = _plan_activo(c)
        caso, h = _caso(c, plan)
        c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h)
        assert c.get("/api/suscripcion", headers={"X-Suscripcion": plan}).json()["usos_periodo"] == 0


def test_cupo_agotado_vuelve_a_orientacion_sin_ia(cfg_cobro):
    with _cliente(cfg_cobro) as c:
        plan = _plan_activo(c)
        for _ in range(2):
            caso, h = _caso(c, plan)
            assert c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                          headers=h).json()["analisis_ia_disponible"]
        caso, h = _caso(c, plan)
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h).json()
    assert r["ia_requiere_suscripcion"] and r["urgencia"]


def test_pendiente_codigo_falso_y_vencido_no_habilitan(cfg_cobro):
    with _cliente(cfg_cobro) as c:
        pendiente = c.post("/api/suscripcion").json()["codigo"]
        for codigo in (pendiente, "codigo-inventado"):
            caso, h = _caso(c, codigo)
            assert c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                          headers=h).json()["ia_requiere_suscripcion"]
        plan = _plan_activo(c)
        with c.app.state.db.sesiones() as db:
            sus = suscripciones.por_token(db, plan)
            sus.activa_hasta = ahora() - timedelta(minutes=1)
            db.commit()
        caso, h = _caso(c, plan)
        assert c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                      headers=h).json()["ia_requiere_suscripcion"]
        assert c.get("/api/suscripcion", headers={"X-Suscripcion": plan}).json()["estado"] == "vencida"


def test_cancelar_mantiene_hasta_fin_de_periodo_y_pendiente_se_borra(cfg_cobro):
    with _cliente(cfg_cobro) as c:
        plan = _plan_activo(c)
        r = c.post("/api/suscripcion/cancelar", headers={"X-Suscripcion": plan}).json()
        assert r["estado"] == "cancelada" and r["vigente"] and not r["renueva"]
        pendiente = c.post("/api/suscripcion").json()["codigo"]
        assert c.post("/api/suscripcion/cancelar", headers={"X-Suscripcion": pendiente}).json() == {
            "estado": "eliminada"}
        assert c.get("/api/suscripcion", headers={"X-Suscripcion": pendiente}).status_code == 404


def test_renovar_extiende_el_periodo(cfg_cobro):
    with _cliente(cfg_cobro) as c:
        plan = _plan_activo(c)
        hasta1 = c.get("/api/suscripcion", headers={"X-Suscripcion": plan}).json()["activa_hasta"]
        c.post("/api/pagos/simulado/confirmar", headers={"X-Suscripcion": plan})
        hasta2 = c.get("/api/suscripcion", headers={"X-Suscripcion": plan}).json()["activa_hasta"]
    assert hasta2 > hasta1


def test_suscripcion_no_guarda_datos_personales_ni_vinculo_con_casos():
    columnas = set(Suscripcion.__table__.columns.keys())
    assert not columnas & {"nombre", "correo", "email", "rut", "ip", "caso_id", "telefono"}
    assert "token_hash" in columnas and "token" not in columnas


def test_identificacion_con_claude_exige_plan_y_con_gemini_no(cfg_cobro):
    a = AnalizadorFalso(identificacion=identificacion_ejemplo())
    with TestClient(create_app(cfg_cobro, a)) as c:
        r = c.post("/api/identificar", data={"consentimiento_ia": "true"},
                   files={"foto": ("a.jpg", jpeg(), "image/jpeg")}).json()
        assert r["estado"] == "requiere_suscripcion" and a.identificaciones == 0
        plan = _plan_activo(c)
        r = c.post("/api/identificar", data={"consentimiento_ia": "true"}, headers={"X-Suscripcion": plan},
                   files={"foto": ("a.jpg", jpeg(), "image/jpeg")}).json()
        assert r["estado"] == "identificado"
    cfg_g = cfg_cobro.model_copy(update={"gemini_api_key": "k"})
    with TestClient(create_app(cfg_g, AnalizadorFalso())) as c:
        assert c.get("/api/catalogo").json()["identificacion"]["requiere_plan"] is False


def test_pagos_simulados_prohibidos_en_produccion(cfg_cobro):
    with pytest.raises(ConfiguracionPagoInvalida):
        crear_proveedor(cfg_cobro.model_copy(update={"entorno": "produccion"}))
    assert crear_proveedor(cfg_cobro.model_copy(update={"cobro_ia": False, "entorno": "produccion"})) is None
