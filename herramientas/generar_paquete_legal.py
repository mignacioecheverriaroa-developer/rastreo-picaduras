"""Genera docs/sercotec/paquete_revision_legal.pdf con los documentos legales (requiere playwright y Chrome).

Uso: python herramientas/generar_paquete_legal.py
"""
import re, sys
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from app.config import Settings
cfg = Settings()
LEGAL = {"responsable.nombre": cfg.responsable_nombre, "responsable.rut": cfg.responsable_rut,
         "responsable.domicilio": cfg.responsable_domicilio, "responsable.contacto": cfg.contacto_privacidad,
         "retencion_horas": str(cfg.retencion_horas), "version_consentimiento": cfg.version_consentimiento,
         "proveedor_ia": "Anthropic, PBC (Estados Unidos)",
         "precio_plan": f"${cfg.precio_mensual_clp:,}".replace(",", "."), "limite_plan": str(cfg.limite_analisis_mes),
         "dias_plan": str(cfg.dias_suscripcion)}

def pagina_html(nombre):
    html = (R / "static" / nombre).read_text()
    main = re.search(r"<main>(.*)</main>", html, re.S).group(1)
    main = re.sub(r'<p class="nota nota--centro">.*?</p>', "", main, flags=re.S)
    def rellenar(m):
        return f"<{m.group(1)}{m.group(2)}>{LEGAL.get(m.group(3), m.group(4))}</{m.group(1)}>"
    main = re.sub(r'<(b|span)([^>]*data-legal="([^"]+)"[^>]*)>(.*?)</\1>', rellenar, main)
    main = re.sub(r'\sclass="[^"]*"', "", main)
    main = re.sub(r"<h1[^>]*>.*?</h1>", "", main, count=1, flags=re.S)
    main = re.sub(r"<h2>(?=\d+\.)", "<h3>", main)
    return main

def listas(texto):
    """Python-Markdown exige una línea en blanco antes de cada lista."""
    out, prev = [], ""
    es_item = lambda l: bool(re.match(r"\s*(- |\d+\. )", l))
    for linea in texto.split("\n"):
        if es_item(linea) and prev.strip() and not es_item(prev) and not prev.startswith("|"):
            out.append("")
        out.append(linea)
        prev = linea
    return "\n".join(out)

def md(ruta):
    texto = (R / ruta).read_text()
    texto = re.sub(r"\A# .*\n", "", texto)  # el título ya lo pone el anexo
    texto = listas(texto)
    texto = re.sub(r"\[([^\]]+)\]\((?!http)[^)]+\)", r"\1", texto)  # enlaces internos -> texto
    return markdown.markdown(texto, extensions=["tables"])

secciones = [
    ("Consultas para Sercotec", md("docs/sercotec/consultas.md")),
    ("Resumen del proyecto", markdown.markdown(listas(f"""
**Rastreo de Picaduras** es una aplicación web móvil, aún no publicada, de orientación en salud para picaduras y mordeduras de insectos, arácnidos y animales presentes en Chile.

**Origen y propósito:** proyecto de {cfg.responsable_nombre}, estudiante de la carrera Analista Programador Computacional en el CFT Estatal de la Región Metropolitana, sede Peñaflor. Es una app en beneficio de las personas, para el cuidado de su salud, y pensada como ayuda a la comunidad frente al problema de la araña de rincón.

**Uso previsto:** indicar con qué urgencia consultar a un profesional de la salud (emergencia 131, urgencia el mismo día, consulta en 24 horas o consulta médica) y entregar primeros auxilios generales basados en guías del MINSAL. **No diagnostica, no indica tratamientos ni medicamentos y no es un dispositivo médico.**

**Flujo de datos:**
1. El usuario acepta tres consentimientos obligatorios (orientación y no diagnóstico; tratamiento de datos de salud; mayoría de edad o tutoría) y uno **opcional y separado** para el análisis de fotos con inteligencia artificial.
2. Si autoriza la IA, sube de 1 a 3 fotos. El servidor elimina sus metadatos (incluida la ubicación GPS) y las guarda **cifradas**.
3. El usuario responde preguntas cerradas sobre sus síntomas.
4. Si hay autorización, las fotos y respuestas se envían a Anthropic, PBC (EE. UU.) para un análisis estructurado.
5. Reglas basadas en el MINSAL combinan todo en una recomendación. La IA puede subir la urgencia, nunca bajarla.
6. De forma opcional, el usuario puede hacer un control con una foto nueva a las 12-24 horas.
7. **Todo se borra automáticamente a las {cfg.retencion_horas} horas.** El usuario puede descargar o borrar sus datos en cualquier momento.

**Identificar un animal (función aparte):** con el consentimiento para IA, el usuario puede fotografiar una araña o un insecto para saber qué especie podría ser, qué tan peligrosa es y cómo prevenir accidentes. Esa foto se analiza y se descarta en el momento: no se guarda ni se asocia a un caso.

**No se recopilan** nombre, RUT, correo, teléfono, ubicación ni dirección IP.

**Responsable:** {cfg.responsable_nombre}, RUT {cfg.responsable_rut}, {cfg.responsable_domicilio}. Contacto: {cfg.contacto_privacidad}.
"""))),
    ("Política de privacidad", pagina_html("privacidad.html")),
    ("Términos de uso y uso previsto", pagina_html("terminos.html")),
    ("Cómo se genera la recomendación", pagina_html("como-funciona.html")),
    ("Registro de actividades de tratamiento", md("docs/ley_21719/registro_actividades.md")),
    ("Evaluación de impacto", md("docs/ley_21719/evaluacion_impacto.md")),
    ("Protocolo ante vulneraciones de seguridad", md("docs/ley_21719/protocolo_incidentes.md")),
    ("Procedimiento de derechos de los titulares", md("docs/ley_21719/procedimiento_derechos.md")),
]

indice = "".join(f"<li>{t}</li>" for t, _ in secciones)
cuerpo = "".join(f'<section class="sec"><p class="etq">Anexo {i}</p><h1>{t}</h1>{h}</section>'
                 for i, (t, h) in enumerate(secciones, 1))
fuente = (R / "static/fuentes").as_uri()
html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Nunito; font-weight: 400; src: url('{fuente}/nunito-latin-400-normal.woff2'); }}
@font-face {{ font-family: Nunito; font-weight: 700; src: url('{fuente}/nunito-latin-700-normal.woff2'); }}
@font-face {{ font-family: Nunito; font-weight: 800; src: url('{fuente}/nunito-latin-800-normal.woff2'); }}
@font-face {{ font-family: Fredoka; font-weight: 600; src: url('{fuente}/fredoka-latin-600-normal.woff2'); }}
@page {{ size: Letter; margin: 22mm 20mm 20mm; }}
body {{ font-family: Nunito, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #2B2A33; }}
h1, h2, h3 {{ font-family: Fredoka, sans-serif; font-weight: 600; color: #1F6F6A; line-height: 1.2; }}
h1 {{ font-size: 20pt; margin: 0 0 10pt; }} h2 {{ font-size: 14pt; margin: 16pt 0 6pt; }} h3 {{ font-size: 12pt; margin: 12pt 0 4pt; }}
.sec {{ page-break-before: always; }} .etq {{ color: #5E5A57; font-size: 9pt; text-transform: uppercase; letter-spacing: .08em; margin: 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.8pt; margin: 8pt 0; page-break-inside: auto; }}
th, td {{ border: 1px solid #DCD3C4; padding: 4pt 5pt; text-align: left; vertical-align: top; }}
th {{ background: #DDEFEA; }} tr {{ page-break-inside: avoid; }}
hr {{ border: 0; border-top: 1px solid #DCD3C4; margin: 14pt 0; }}
section > section, div.bloque {{ margin-bottom: 8pt; }} a {{ color: #1F6F6A; }}
.portada {{ height: 230mm; display: flex; flex-direction: column; justify-content: center; }}
.portada h1 {{ font-size: 28pt; }} .portada p {{ font-size: 12pt; margin: 4pt 0; }}
.caja {{ border: 2px solid #1F6F6A; border-radius: 10pt; padding: 12pt 16pt; margin-top: 18pt; font-size: 10.5pt; }}
</style></head><body>
<div class="portada">
  <p class="etq">Antecedentes para asesoría legal</p>
  <h1>Rastreo de Picaduras</h1>
  <p>Aplicación web de orientación sobre picaduras y mordeduras de animales presentes en Chile</p>
  <p><b>Solicitante:</b> {cfg.responsable_nombre} · RUT {cfg.responsable_rut}</p>
  <p><b>Domicilio:</b> {cfg.responsable_domicilio}</p>
  <p><b>Formación:</b> estudiante de Analista Programador Computacional, CFT Estatal RM, sede Peñaflor</p>
  <p><b>Contacto:</b> {cfg.contacto_privacidad}</p>
  <p><b>Fecha:</b> 12 de noviembre de 2026</p>
  <div class="caja"><b>Contenido</b><ol>{indice}</ol></div>
</div>
{cuerpo}
</body></html>"""
salida = R / "docs/sercotec"
(salida / "paquete.html").write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = b.new_page(); pg.goto((salida / "paquete.html").as_uri()); pg.wait_for_timeout(500)
    pg.pdf(path=str(salida / "paquete_revision_legal.pdf"), format="Letter", print_background=True,
           display_header_footer=True, header_template="<span></span>",
           footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#888">Rastreo de Picaduras · Antecedentes para asesoría legal · <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
           margin={"top": "20mm", "bottom": "18mm", "left": "18mm", "right": "18mm"})
    b.close()
(salida / "paquete.html").unlink()
print("ok")
