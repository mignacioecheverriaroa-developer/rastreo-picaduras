"""La interfaz debe funcionar bajo la CSP estricta de la app (sin estilos ni scripts en línea, sin terceros)."""
import re
from pathlib import Path

ESTATICOS = Path(__file__).resolve().parent.parent / "static"


def test_html_sin_estilos_ni_scripts_en_linea():
    for pagina in ("index.html", "privacidad.html", "terminos.html", "como-funciona.html", "offline.html"):
        html = (ESTATICOS / pagina).read_text()
        assert " style=" not in html, pagina
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html), f"script en línea en {pagina}"
        assert not re.search(r"\son[a-z]+=", html), f"manejador en línea en {pagina}"


def test_dibujos_compatibles_con_csp():
    js = (ESTATICOS / "avatares.js").read_text()
    assert "style=" not in js
    assert "<script" not in js and "javascript:" not in js


def test_sin_recursos_de_terceros():
    """Nada se carga desde terceros (scripts, estilos, fuentes, imágenes, peticiones). Los enlaces que el
    usuario abre a propósito, como el mapa, sí se permiten."""
    html = (ESTATICOS / "index.html").read_text()
    assert not re.search(r'<(script|img|link|iframe)[^>]+(src|href)="https?://', html)
    assert not re.search(r"url\(['\"]?https?://", (ESTATICOS / "app.css").read_text())
    assert not re.search(r"fetch\(\s*[`'\"]https?://", (ESTATICOS / "app.js").read_text())


def test_interfaz_servida_con_cabeceras(client):
    r = client.get("/")
    assert r.status_code == 200 and "Rastreo de Picaduras" in r.text
    assert "script-src 'self'" in r.headers["Content-Security-Policy"]
    for recurso in ("/app.js", "/avatares.js", "/app.css", "/fuentes/nunito-latin-400-normal.woff2"):
        assert client.get(recurso).status_code == 200, recurso


def test_app_instalable(client):
    r = client.get("/manifest.webmanifest")
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/manifest+json")
    m = r.json()
    assert m["display"] == "standalone" and any(i.get("purpose") == "maskable" for i in m["icons"])
    for icono in m["icons"]:
        assert client.get(icono["src"]).status_code == 200, icono["src"]


def test_service_worker_no_guarda_datos_de_salud():
    sw = (ESTATICOS / "sw.js").read_text()
    assert 'url.pathname.startsWith("/api/")' in sw  # las respuestas de la API nunca pasan por el caché
    for recurso in re.findall(r'"(/[^"]*)"', sw[sw.index("INTERFAZ"):sw.index("];")]):
        assert (ESTATICOS / recurso.lstrip("/")).exists() or recurso == "/", recurso


def test_ids_usados_en_app_js_existen_en_index():
    import re
    from pathlib import Path
    raiz = Path(__file__).parent.parent / "static"
    js, html = (raiz / "app.js").read_text(), (raiz / "index.html").read_text()
    ids = set(re.findall(r'\$\("#([a-zA-Z0-9_-]+)', js))
    faltan = sorted(i for i in ids if f'id="{i}"' not in html)
    assert not faltan, faltan
