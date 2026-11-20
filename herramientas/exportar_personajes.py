"""Exporta los personajes de personajes.py a static/avatares.js (sin atributos style, compatible con la CSP).

Uso: python herramientas/exportar_personajes.py
"""
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import personajes as S  # noqa: E402

SALIDA = AQUI.parent / "static" / "avatares.js"


def limpiar(markup: str) -> str:
    """Quita tamaño fijo y style del <svg> raíz; el tamaño lo pone el CSS (.av)."""
    markup = re.sub(r'<svg viewBox="([^"]+)" width="[^"]+" height="[^"]+" ([^>]*?) style="[^"]*">',
                    r'<svg viewBox="\1" class="av" \2>', markup, count=1)
    assert "style=" not in markup, "quedó un atributo style"
    return markup


def icono(nombre):
    m = S.icono(nombre, 24, "currentColor")
    m = re.sub(r' width="24" height="24"', ' class="ic"', m, count=1)
    return m.replace(' style="display: block; flex: none"', "")


guias = {}
for clave, fn in {"pita": S.pita, "ana": S.ana, "chinita": S.chinita, "toby": S.perro_guia, "michi": S.gato_guia}.items():
    guias[clave] = {m: limpiar(fn(160, mood=m)) for m in ("feliz", "preocupada")}

ALERTA = {"arana", "arana_trigo", "murcielago"}
bichos = {t: limpiar(S.bicho(t, "kawaii", 64, alerta=t in ALERTA))
          for t in ("arana", "arana_trigo", "zancudo", "abeja", "avispa", "perro", "gato", "murcielago")}
bichos |= {t: limpiar(S.bicho2(t, 64, alerta=t == "vinchuca")) for t in S.FONDOS}

# Avatar humano como plantilla JS: ${...} se rellena con valores validados contra listas cerradas
huecos = {"piel": "${c.piel}", "pelo": "${c.colorPelo}", "ropa": "${c.ropa}",
          "disp": lambda kind, n: "${d('" + kind + "','" + n + "')}"}
plantillas = {m: limpiar(S.humano(160, mood=m, huecos=huecos, label="Avatar del guía")) for m in ("feliz", "preocupada")}
for t in plantillas.values():
    assert "`" not in t

ICONOS = ["camara", "galeria", "telefono", "check", "x", "alerta", "pin", "sol", "regla", "enfoque", "lapiz",
          "agua", "frasco", "flecha", "escudo", "enviar", "calendario", "comparar", "lupa"]

js = f"""/* Personajes de Rastreo de Picaduras. Archivo GENERADO desde las herramientas de diseño: no editar a mano.
   Todos los dibujos son originales. Los valores que entran a la plantilla humana se validan contra listas cerradas. */
"use strict";
const AVATARES = (() => {{
  const GUIAS = {json.dumps(guias, ensure_ascii=False)};
  const BICHOS = {json.dumps(bichos, ensure_ascii=False)};
  const ICONOS = {json.dumps({n: icono(n) for n in ICONOS}, ensure_ascii=False)};
  const OPCIONES = {{
    piel: [["#F3D5BE", "Clara"], ["#E0AC85", "Media clara"], ["#C68B63", "Media"], ["#9A6440", "Morena"], ["#6B4329", "Oscura"]],
    colorPelo: [["#2E211C", "Negro"], ["#6B3E26", "Castaño"], ["#B7793F", "Miel"], ["#D9B26F", "Rubio"], ["#9AA0A6", "Canoso"]],
    ropa: [["#1F6F6A", "Verde azulado"], ["#4338CA", "Índigo"], ["#E8694A", "Coral"], ["#C9971C", "Mostaza"]],
    pelo: [["corto", "Corto"], ["largo", "Largo"], ["rizado", "Rizado"], ["mono", "Moño"], ["rapado", "Rapado"]],
    acc: [["ninguno", "Nada"], ["sombrero", "Sombrero"], ["lentes", "Lentes"], ["estetoscopio", "Estetoscopio"]],
  }};
  const HUMANO_DEFECTO = {{ piel: "#C68B63", colorPelo: "#2E211C", ropa: "#1F6F6A", pelo: "rizado", acc: "estetoscopio" }};

  function validarHumano(cfg) {{
    const limpio = {{}};
    for (const campo of Object.keys(OPCIONES)) {{
      const permitidos = OPCIONES[campo].map((o) => o[0]);
      limpio[campo] = cfg && permitidos.includes(cfg[campo]) ? cfg[campo] : HUMANO_DEFECTO[campo];
    }}
    return limpio;
  }}

  function humano(cfg, mood) {{
    const c = validarHumano(cfg);
    const d = (tipo, nombre) => ((tipo === "pelo" ? c.pelo : c.acc) === nombre ? "inline" : "none");
    return mood === "preocupada"
      ? `{plantillas['preocupada']}`
      : `{plantillas['feliz']}`;
  }}

  return {{ GUIAS, BICHOS, ICONOS, OPCIONES, HUMANO_DEFECTO, validarHumano, humano }};
}})();
"""
open(SALIDA, "w").write(js)
print("escrito", SALIDA, len(js) // 1024, "KB")
