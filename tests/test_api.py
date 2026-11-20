import io

from PIL import Image

from app.prompts import esquema_analisis
from tests.conftest import SINTOMAS_LEVES, AnalizadorFalso, jpeg


def crear(client, fotos=None, consentimiento="true", ia="true"):
    fotos = fotos if fotos is not None else [("fotos", ("x.jpg", jpeg(), "image/jpeg"))]
    return client.post("/api/casos", files=fotos or None, data={"consentimiento": consentimiento, "consentimiento_ia": ia})


def test_flujo_completo_foto_luego_sintomas(client, cfg, analizador):
    r = crear(client)
    assert r.status_code == 201
    caso = r.json()
    h = {"X-Caso-Token": caso["token"]}

    assert client.get(f"/api/casos/{caso['id']}", headers=h).json()["estado"] == "esperando_sintomas"

    r = client.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["urgencia"] == "consulta_medica"
    assert analizador.llamadas == 1

    # No se puede re-analizar el mismo caso (evita costos y resultados contradictorios)
    assert client.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES, headers=h).status_code == 409

    # El usuario puede borrar sus datos: se van la foto y el registro
    assert len(list(cfg.directorio_fotos.iterdir())) == 1
    assert client.delete(f"/api/casos/{caso['id']}", headers=h).status_code == 204
    assert list(cfg.directorio_fotos.iterdir()) == []
    assert client.get(f"/api/casos/{caso['id']}", headers=h).status_code == 404


def test_sin_consentimiento_no_se_guarda_nada(client, cfg):
    assert crear(client, consentimiento="false").status_code == 400
    assert list(cfg.directorio_fotos.iterdir()) == []


def test_token_incorrecto_no_da_acceso(client):
    caso = crear(client).json()
    assert client.get(f"/api/casos/{caso['id']}", headers={"X-Caso-Token": "otro"}).status_code == 404
    assert client.get(f"/api/casos/{caso['id']}").status_code == 404


def test_archivos_que_no_son_imagen_se_rechazan(client, cfg):
    r = crear(client, [("fotos", ("../../virus.exe", b"MZ\x90\x00", "image/jpeg"))])
    assert r.status_code == 422
    assert list(cfg.directorio_fotos.iterdir()) == []


def test_maximo_de_fotos(client):
    fotos = [("fotos", (f"{i}.jpg", jpeg(), "image/jpeg")) for i in range(4)]
    assert crear(client, fotos).status_code == 400


def test_se_eliminan_metadatos_gps_y_se_reduce_tamano(client, cfg):
    exif = Image.Exif()
    exif[0x8825] = {2: (33.0, 26.0, 0.0)}  # GPSInfo
    exif[0x010F] = "MarcaCelular"
    crear(client, [("fotos", ("gps.jpg", jpeg(4000, 3000, exif=exif.tobytes()), "image/jpeg"))])
    guardada = next(cfg.directorio_fotos.iterdir())
    with Image.open(guardada) as img:  # sin clave configurada (desarrollo) la foto queda como JPEG
        assert not img.getexif()
        assert max(img.size) <= cfg.lado_max_px


def test_si_la_ia_falla_igual_hay_resultado_con_reglas(cfg):
    from fastapi.testclient import TestClient
    from app.main import create_app
    with TestClient(create_app(cfg, AnalizadorFalso(None))) as c:
        caso = crear(c).json()
        r = c.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                   headers={"X-Caso-Token": caso["token"]})
        assert r.status_code == 200
        assert r.json()["analisis_ia_disponible"] is False
        assert r.json()["urgencia"] == "consulta_24h"


def test_limite_de_analisis_por_ip(client):
    codigos = []
    for _ in range(6):
        caso = crear(client).json()
        codigos.append(client.post(f"/api/casos/{caso['id']}/analisis", json=SINTOMAS_LEVES,
                                   headers={"X-Caso-Token": caso["token"]}).status_code)
    assert codigos[:5] == [200] * 5 and codigos[5] == 429


def test_cabeceras_de_seguridad(client):
    r = client.get("/api/catalogo")
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["Cache-Control"] == "no-store"


def test_esquema_ia_cumple_requisitos_de_salida_estructurada():
    def revisar(nodo):
        if nodo.get("type") == "object":
            assert nodo["additionalProperties"] is False
            assert set(nodo["required"]) == set(nodo["properties"])
            for hijo in nodo["properties"].values():
                revisar(hijo)
        if nodo.get("type") == "array":
            revisar(nodo["items"])
    revisar(esquema_analisis())
    from app.prompts import esquema_comparacion
    revisar(esquema_comparacion())


def test_imagen_png_se_convierte_a_jpeg(client, cfg):
    buf = io.BytesIO()
    Image.new("RGBA", (500, 500), (0, 0, 0, 0)).save(buf, format="PNG")
    assert crear(client, [("fotos", ("a.png", buf.getvalue(), "image/png"))]).status_code == 201
    assert next(cfg.directorio_fotos.iterdir()).suffix == ".jpg"
