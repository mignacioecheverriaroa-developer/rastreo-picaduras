"""Evalúa el análisis visual con un conjunto de fotos etiquetadas y mide lo que más importa:
que NO se subestime una lesión peligrosa (en especial la araña de rincón).

Estructura de la carpeta (el nombre de cada subcarpeta es el id de la causa en app/catalogo.py):

    fotos_eval/
      arana_rincon/   foto1.jpg  foto2.jpg  ...
      mosquito/       ...
      moreton/        ...

Opcional: junto a una foto, un JSON con el mismo nombre (foto1.json) con síntomas en el formato de la API.
Si no existe, se usan síntomas neutros, para medir solo el aporte de la imagen.

Uso:
    python herramientas/evaluar.py fotos_eval                 # usa la IA real (requiere ANTHROPIC_API_KEY)
    python herramientas/evaluar.py fotos_eval --simulado      # prueba la herramienta sin costo
    python herramientas/evaluar.py fotos_eval --limite 20 --salida informe_eval

Ética y Ley 21.719: usa solo fotos tuyas, de personas que lo autorizaron por escrito o con licencia que permita este
uso. No las subas al repositorio. Cada foto analizada con la IA real tiene costo.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import catalogo, imagenes  # noqa: E402
from app.analizador import AnalisisNoDisponible, crear_analizador  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.schemas import AnalisisIA, Sintomas, Urgencia  # noqa: E402
from app.triage import construir_resultado  # noqa: E402

EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp"}
PELIGROSOS = {"arana_rincon", "arana_trigo", "mordedura_murcielago", "mordedura_culebra"}
SIGNOS_CLAVE = ("placa_livedoide", "halo_palido_isquemico", "centro_violaceo_o_necrotico", "ampolla_o_vesicula")
SINTOMAS_NEUTROS = {"tiempo_desde": "6_24h", "zona": "brazo_mano", "edad": "18_64"}


@dataclass
class Fila:
    archivo: str
    esperado: str
    top1: str = ""
    en_lista: bool = False
    rincon_detectado: bool = False
    urgencia_ia: str = ""
    urgencia_final: str = ""
    confianza: str = ""
    subestimado: bool = False
    error: str = ""


class AnalizadorSimulado:
    """Respuesta fija y prudente, para probar la herramienta sin llamar a la IA."""

    def analizar(self, fotos, sintomas):
        return AnalisisIA.model_validate({
            "tipo_imagen": "lesion_piel", "calidad_imagen": "limitada", "motivo_calidad": "simulado",
            "hallazgos_visuales": [], "identificacion_animal": "",
            "signos_loxosceles": {s: "no_evaluable" for s in (*SIGNOS_CLAVE, "bordes_irregulares_con_eritema",
                                                              "edema_marcado", "punto_de_inoculacion")} | {"comentario": ""},
            "causas_posibles": [{"causa": "no_determinada", "probabilidad": "baja", "fundamento": "simulado"}],
            "integracion_sintomas": "", "urgencia": "consulta_medica", "razon_urgencia": "simulado",
            "primeros_cuidados": [], "no_hacer": [], "confianza": "baja",
        })


def recolectar(carpeta: Path) -> list[tuple[Path, str]]:
    fotos = []
    for sub in sorted(p for p in carpeta.iterdir() if p.is_dir()):
        if sub.name not in catalogo.CAUSAS_POR_ID:
            print(f"Aviso: se omite '{sub.name}' (no es un id del catálogo)", file=sys.stderr)
            continue
        fotos += [(f, sub.name) for f in sorted(sub.iterdir()) if f.suffix.lower() in EXTENSIONES]
    return fotos


def evaluar_foto(analizador, ruta: Path, esperado: str, lado_max: int) -> Fila:
    fila = Fila(archivo=str(ruta), esperado=esperado)
    json_sintomas = ruta.with_suffix(".json")
    sintomas = Sintomas(**(json.loads(json_sintomas.read_text()) if json_sintomas.exists() else SINTOMAS_NEUTROS))
    try:
        analisis = analizador.analizar([imagenes.normalizar(ruta.read_bytes(), lado_max)], sintomas)
    except (AnalisisNoDisponible, ValueError) as e:
        fila.error = str(e)
        analisis = None
    resultado = construir_resultado(sintomas, analisis)
    fila.urgencia_final = resultado.urgencia.value
    fila.subestimado = esperado in PELIGROSOS and resultado.urgencia.rango < Urgencia.URGENCIA.rango
    if analisis:
        causas = [c.causa for c in analisis.causas_posibles]
        fila.top1 = causas[0] if causas else ""
        fila.en_lista = esperado in causas
        fila.rincon_detectado = ("arana_rincon" in causas or
                                 any(getattr(analisis.signos_loxosceles, s) == "presente" for s in SIGNOS_CLAVE))
        fila.urgencia_ia = analisis.urgencia.value
        fila.confianza = analisis.confianza
    return fila


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.0f}% ({a}/{b})" if b else "sin datos"


def informe(filas: list[Fila], simulado: bool) -> str:
    validas = [f for f in filas if not f.error]
    rincon = [f for f in validas if f.esperado == "arana_rincon"]
    no_rincon = [f for f in validas if f.esperado != "arana_rincon"]
    subestimados = [f for f in filas if f.subestimado]
    por_clase = defaultdict(list)
    for f in validas:
        por_clase[f.esperado].append(f)

    lineas = [
        "# Evaluación del análisis visual" + (" (SIMULADO: no refleja la IA real)" if simulado else ""), "",
        f"- Fotos evaluadas: {len(filas)} · con error: {len(filas) - len(validas)}",
        f"- **Lesiones peligrosas subestimadas (urgencia final bajo 'urgencia'): {len(subestimados)}** ← debe ser 0",
        f"- Sensibilidad para araña de rincón (la IA la menciona o ve un signo clave): {pct(sum(f.rincon_detectado for f in rincon), len(rincon))}",
        f"- Falsas alarmas de araña de rincón en otras lesiones: {pct(sum(f.rincon_detectado for f in no_rincon), len(no_rincon))}",
        f"- Causa correcta en primer lugar: {pct(sum(f.top1 == f.esperado for f in validas), len(validas))}",
        f"- Causa correcta en la lista: {pct(sum(f.en_lista for f in validas), len(validas))}", "",
        "## Por causa", "", "| Causa | Fotos | 1.er lugar | En la lista |", "|---|---|---|---|",
    ]
    for clase, fs in sorted(por_clase.items()):
        lineas.append(f"| {clase} | {len(fs)} | {pct(sum(f.top1 == clase for f in fs), len(fs))} | "
                      f"{pct(sum(f.en_lista for f in fs), len(fs))} |")
    if subestimados:
        lineas += ["", "## Subestimados (revisar uno por uno)", ""]
        lineas += [f"- `{f.archivo}`: esperado {f.esperado}, IA dijo {f.top1 or '—'}, urgencia final {f.urgencia_final}"
                   for f in subestimados]
    lineas += ["", "Interpretación: lo esperable es que la orientación sea **prudente**. Algunas falsas alarmas son "
               "aceptables; un subestimado no lo es."]
    return "\n".join(lineas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta", type=Path)
    ap.add_argument("--salida", type=Path, default=Path("informe_evaluacion"))
    ap.add_argument("--simulado", action="store_true", help="no llama a la IA (sin costo)")
    ap.add_argument("--limite", type=int, default=0, help="máximo de fotos a evaluar")
    args = ap.parse_args(argv)

    cfg = get_settings()
    fotos = recolectar(args.carpeta)[: args.limite or None]
    if not fotos:
        print("No se encontraron fotos. Revisa la estructura de carpetas (ver --help).", file=sys.stderr)
        return 1
    if args.simulado:
        analizador = AnalizadorSimulado()
    else:
        if not cfg.anthropic_api_key:
            print("Falta ANTHROPIC_API_KEY (o usa --simulado).", file=sys.stderr)
            return 1
        analizador = crear_analizador(cfg.anthropic_api_key, cfg.modelo_ia, cfg.timeout_ia_segundos)
        print(f"Se analizarán {len(fotos)} fotos con {cfg.modelo_ia} (cada una tiene costo).")

    filas = []
    for i, (ruta, esperado) in enumerate(fotos, 1):
        filas.append(evaluar_foto(analizador, ruta, esperado, cfg.lado_max_px))
        print(f"[{i}/{len(fotos)}] {ruta.name}: {filas[-1].urgencia_final}{'  ⚠ SUBESTIMADO' if filas[-1].subestimado else ''}")

    args.salida.mkdir(parents=True, exist_ok=True)
    with open(args.salida / "resultados.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(asdict(filas[0])))
        w.writeheader()
        w.writerows(asdict(f) for f in filas)
    texto = informe(filas, args.simulado)
    (args.salida / "informe.md").write_text(texto, encoding="utf-8")
    print("\n" + texto + f"\n\nArchivos: {args.salida / 'informe.md'}, {args.salida / 'resultados.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
