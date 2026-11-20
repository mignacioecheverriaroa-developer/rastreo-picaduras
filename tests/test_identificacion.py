"""Identificar un animal: reglas de seguridad, catálogo de especies y endpoint (que no guarda nada)."""
import io

from fastapi.testclient import TestClient
from PIL import Image

from app import especies
from app.identificacion import construir
from app.main import create_app
from app.prompts import SYSTEM_PROMPT_IDENTIFICACION, esquema_identificacion
from tests.conftest import AnalizadorFalso, identificacion_ejemplo, jpeg


def cand(especie, prob="media", fundamento="Rasgos compatibles."):
    return {"especie": especie, "probabilidad": prob, "fundamento": fundamento}


# ---------------------------------------------------------------- catálogo

def test_fichas_completas_y_sin_pedir_tocar():
    for e in especies.ESPECIES:
        assert e.peligro in especies.PELIGRO
        assert e.rasgos_para_ia
        assert all(f in especies.FUENTES_ESPECIES for f in e.fuentes)
        texto = " ".join((e.resumen, e.si_te_pica, *e.si_la_encuentras, *e.prevencion)).lower()
        for prohibido in ("tómala", "agárrala", "atrápala con la mano", "tócala"):
            assert prohibido not in texto, (e.id, prohibido)
    # las especies peligrosas tienen fuentes oficiales y piden no tocar
    for id_ in ("arana_rincon", "arana_trigo", "vinchuca", "mosquito_aedes"):
        assert especies.ESPECIES_POR_ID[id_].fuentes


def test_causas_enlazadas_existen_en_el_triage():
    from app.catalogo import CAUSAS_POR_ID
    for e in especies.ESPECIES:
        assert e.causa is None or e.causa in CAUSAS_POR_ID, e.id


def test_dibujos_existen_en_avatares():
    from pathlib import Path
    js = (Path(__file__).parent.parent / "static" / "avatares.js").read_text()
    for e in especies.ESPECIES:
        assert e.id == "no_identificable" or f'"{e.dibujo}": "<svg' in js, e.dibujo


def test_esquema_y_prompt_usan_el_catalogo():
    enum = esquema_identificacion()["properties"]["candidatos"]["items"]["properties"]["especie"]["enum"]
    assert set(enum) == set(especies.IDS_ESPECIES)
    for e in especies.ESPECIES:
        assert f"`{e.id}`" in SYSTEM_PROMPT_IDENTIFICACION
    assert "Nunca sugieras tomar, tocar" in SYSTEM_PROMPT_IDENTIFICACION


# ---------------------------------------------------------------- reglas

def test_arana_tigre_identificada_sin_alertas():
    r = construir(identificacion_ejemplo())
    assert r.estado == "identificado"
    assert r.principal["id"] == "arana_tigre"
    assert r.titulo.startswith("Se parece mucho a")
    assert r.alertas == []


def test_rincon_no_descartada_siempre_alerta_aunque_la_ia_no_la_proponga():
    r = construir(identificacion_ejemplo(candidatos=[cand("otra_arana", "media")], rincon_descartada="no"))
    assert r.principal["id"] == "otra_arana"
    assert [a["especie"] for a in r.alertas] == ["arana_rincon"]
    assert any(o["id"] == "arana_rincon" for o in r.otras)


def test_a_igual_probabilidad_gana_la_mas_peligrosa():
    r = construir(identificacion_ejemplo(candidatos=[cand("otra_arana", "media"), cand("arana_rincon", "media")],
                                         rincon_descartada="no"))
    assert r.principal["id"] == "arana_rincon"
    assert r.alertas[0]["nivel"] == "peligro"


def test_especies_peligrosas_no_quedan_fuera_de_otras():
    r = construir(identificacion_ejemplo(candidatos=[
        cand("zancudo", "alta"), cand("tabano", "media"), cand("hormiga", "media"), cand("mosquito_aedes", "baja")],
        rincon_descartada="no_aplica"))
    assert r.principal["id"] == "zancudo"
    assert "mosquito_aedes" in [o["id"] for o in r.otras]
    assert r.alertas[0]["especie"] == "mosquito_aedes"


def test_vinchuca_y_trigo_alertan():
    r = construir(identificacion_ejemplo(candidatos=[cand("vinchuca", "alta")], rincon_descartada="no_aplica"))
    assert r.alertas[0]["especie"] == "vinchuca" and "SEREMI" in r.alertas[0]["texto"]
    r = construir(identificacion_ejemplo(candidatos=[cand("arana_trigo", "media")], rincon_descartada="si"))
    assert r.alertas[0]["especie"] == "arana_trigo" and "131" in r.alertas[0]["texto"]


def test_foto_insuficiente_no_concluyente_y_mantiene_precaucion():
    r = construir(identificacion_ejemplo(calidad_imagen="insuficiente", candidatos=[cand("otra_arana", "baja")],
                                         rincon_descartada="no", consejo_foto=""))
    assert r.estado == "no_concluyente"
    assert r.principal["id"] == "no_identificable"
    assert "trátala como si lo fuera" in r.mensaje
    assert r.alertas and r.consejo_foto


def test_lesion_y_foto_no_valida():
    assert construir(identificacion_ejemplo(tipo_imagen="lesion_piel", candidatos=[],
                                            rincon_descartada="no_aplica")).estado == "es_lesion"
    r = construir(identificacion_ejemplo(tipo_imagen="no_valida", candidatos=[], rincon_descartada="no_aplica"))
    assert r.estado == "no_valida" and r.principal is None


def test_sin_ia():
    r = construir(None)
    assert r.estado == "sin_ia" and "fichas" in r.mensaje


def test_especie_fuera_del_catalogo_es_rechazada():
    import pytest
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        identificacion_ejemplo(candidatos=[cand("tarantula_goliat")])


# ---------------------------------------------------------------- endpoint

def _enviar(c, datos=None, consentimiento="true"):
    return c.post("/api/identificar", data={"consentimiento_ia": consentimiento},
                  files={"foto": ("a.jpg", datos or jpeg(), "image/jpeg")})


def test_listar_especies(client):
    r = client.get("/api/especies")
    assert r.status_code == 200
    ids = [f["id"] for f in r.json()]
    assert "arana_rincon" in ids and "rasgos_para_ia" not in r.json()[0]


def test_identificar_requiere_consentimiento(cfg):
    a = AnalizadorFalso(identificacion=identificacion_ejemplo())
    with TestClient(create_app(cfg, a)) as c:
        assert _enviar(c, consentimiento="false").status_code == 400
    assert a.identificaciones == 0


def test_identificar_no_guarda_nada(cfg):
    a = AnalizadorFalso(identificacion=identificacion_ejemplo())
    with TestClient(create_app(cfg, a)) as c:
        r = _enviar(c)
    assert r.status_code == 200
    assert r.json()["principal"]["id"] == "arana_tigre"
    assert a.identificaciones == 1
    fotos = cfg.directorio_fotos
    assert not fotos.exists() or not any(fotos.iterdir())


def test_identificar_quita_exif(cfg):
    recibidas = []

    class Espia(AnalizadorFalso):
        def identificar(self, foto):
            recibidas.append(foto)
            return identificacion_ejemplo()

    img = Image.new("RGB", (640, 480), (90, 70, 50))
    exif = img.getexif()
    exif[0x8825] = {2: (33.0, 26.0, 0.0)}  # GPS
    exif[0x010F] = "MarcaCelular"
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)
    with TestClient(create_app(cfg, Espia())) as c:
        assert _enviar(c, buf.getvalue()).status_code == 200
    assert b"MarcaCelular" not in recibidas[0] and b"Exif" not in recibidas[0][:200]


def test_identificar_imagen_invalida_y_sin_ia(cfg):
    with TestClient(create_app(cfg, AnalizadorFalso())) as c:
        assert _enviar(c, b"no es imagen").status_code == 422
        r = _enviar(c)
    assert r.status_code == 200 and r.json()["estado"] == "sin_ia"


def test_identificar_respeta_limite(cfg):
    a = AnalizadorFalso(identificacion=identificacion_ejemplo())
    with TestClient(create_app(cfg, a)) as c:
        codigos = [_enviar(c).status_code for _ in range(cfg.analisis_por_hora_por_ip + 1)]
    assert codigos[-1] == 429
