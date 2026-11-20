"""Personajes originales en SVG de Rastreo de Picaduras (guías, avatar humano, bichos e íconos)."""


def _a(kw):
    return " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in kw.items())


def c(cx, cy, r, **kw):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" {_a(kw)}></circle>'


def e(cx, cy, rx, ry, **kw):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {_a(kw)}></ellipse>'


def p(d, **kw):
    return f'<path d="{d}" {_a(kw)}></path>'


def svg(vb, body, size, label=None, extra_style=""):
    acc = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg viewBox="{vb}" width="{size}" height="{size}" {acc} '
            f'style="display: block; flex: none; {extra_style}">{body}</svg>')


# ---------------- Guías ----------------

def pita(size=150, mood="feliz"):
    """Pita, exploradora con lupa (propuesta A)."""
    ink = "#2B2A33"
    b = [
        c(80, 80, 80, fill="#DDEFEA"),
        p("M36 160 C38 128 58 114 80 114 C102 114 122 128 124 160 Z", fill="#1F6F6A"),
        p("M68 116 L80 130 L92 116", fill="none", stroke="#FFF8EF", stroke_width="4", stroke_linejoin="round"),
        f'<rect x="72" y="100" width="16" height="18" rx="6" fill="#C98B63"></rect>',
        c(114, 92, 11, fill="#3B2A24"),
        c(80, 80, 32, fill="#D89A72"),
        p("M47 82 C45 58 60 48 80 48 C100 48 115 58 113 82 C106 70 96 66 80 66 C64 66 54 70 47 82 Z", fill="#3B2A24"),
        e(80, 54, 47, 9, fill="#E2BC7E"),
        p("M54 54 C54 32 66 22 80 22 C94 22 106 32 106 54 Z", fill="#F1D7A4"),
        f'<rect x="54" y="43" width="52" height="8" fill="#1F6F6A"></rect>',
        c(68, 84, 4.2, fill=ink), c(92, 84, 4.2, fill=ink),
        c(69.5, 82.5, 1.4, fill="#fff"), c(93.5, 82.5, 1.4, fill="#fff"),
        c(61, 94, 5, fill="#E8694A", opacity=".35"), c(99, 94, 5, fill="#E8694A", opacity=".35"),
    ]
    if mood == "preocupada":
        b += [p("M62 78 L73 74", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M98 78 L87 74", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M72 101 Q80 97 88 101", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round")]
    else:
        b += [p("M62 74 Q68 70 74 74", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M86 74 Q92 70 98 74", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M70 97 Q80 107 90 97", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round")]
    b += [p("M112 128 L96 148", stroke="#E8694A", stroke_width="9", stroke_linecap="round"),
          c(124, 114, 17, fill="#FFFFFF", fill_opacity=".55", stroke=ink, stroke_width="5"),
          p("M116 106 Q120 102 126 103", fill="none", stroke="#fff", stroke_width="3", stroke_linecap="round")]
    return svg("0 0 160 160", "".join(b), size, "Pita, la exploradora guía")


def chinita(size=150, mood="feliz"):
    """La Chinita (mariquita), guía de la propuesta B."""
    navy = "#1E1B4B"
    b = [
        c(80, 84, 76, fill="#FFE4E6"),
        p("M66 30 Q60 16 52 13", fill="none", stroke=navy, stroke_width="3.5", stroke_linecap="round"),
        p("M94 30 Q100 16 108 13", fill="none", stroke=navy, stroke_width="3.5", stroke_linecap="round"),
        c(52, 13, 5, fill="#E5484D"), c(108, 13, 5, fill="#E5484D"),
        c(80, 96, 50, fill="#E5484D"),
        p("M80 52 L80 146", stroke=navy, stroke_width="3"),
        c(57, 88, 8, fill=navy), c(103, 88, 8, fill=navy), c(52, 118, 7, fill=navy),
        c(108, 118, 7, fill=navy), c(70, 134, 5, fill=navy), c(90, 134, 5, fill=navy),
        c(80, 52, 29, fill=navy),
        e(69, 50, 8.5, 9.5, fill="#fff"), e(91, 50, 8.5, 9.5, fill="#fff"),
        c(70, 52, 5, fill=navy), c(92, 52, 5, fill=navy),
        c(72, 49.5, 1.8, fill="#fff"), c(94, 49.5, 1.8, fill="#fff"),
        c(60, 62, 4.5, fill="#FF8FA3"), c(100, 62, 4.5, fill="#FF8FA3"),
    ]
    if mood == "preocupada":
        b += [p("M60 40 L72 35", stroke="#fff", stroke_width="3", stroke_linecap="round"),
              p("M100 40 L88 35", stroke="#fff", stroke_width="3", stroke_linecap="round"),
              p("M73 68 Q80 63 87 68", fill="none", stroke="#fff", stroke_width="3", stroke_linecap="round")]
    else:
        b += [p("M72 64 Q80 72 88 64", fill="none", stroke="#fff", stroke_width="3", stroke_linecap="round")]
    b += [p("M62 80 Q62 104 80 106 Q98 104 98 80", fill="none", stroke="#FFD15C", stroke_width="4.5",
            stroke_linecap="round"),
          c(80, 108, 7, fill="#FFD15C", stroke=navy, stroke_width="2.5")]
    return svg("0 0 160 160", "".join(b), size, "La Chinita, guía de la app")


def ana(size=56, mood="feliz"):
    """Dra. Ana, ilustración de línea (propuesta C)."""
    ink = "#102A43"
    b = [
        c(80, 80, 80, fill="#DCE6F5"),
        p("M30 160 C32 126 54 112 80 112 C106 112 128 126 130 160 Z", fill="#fff", stroke=ink, stroke_width="3"),
        p("M80 112 L80 160", stroke=ink, stroke_width="3"),
        p("M66 114 Q62 138 74 146", fill="none", stroke="#2F5DA8", stroke_width="3.5", stroke_linecap="round"),
        c(76, 148, 4, fill="#2F5DA8"),
        f'<rect x="71" y="96" width="18" height="18" rx="7" fill="#E8BFA0" stroke="{ink}" stroke-width="3"></rect>',
        p("M46 92 C40 52 60 36 82 36 C106 36 122 54 114 92 C112 80 108 70 100 64 C90 72 70 74 54 70 C50 76 48 84 46 92 Z",
          fill="#3A2E2A"),
        c(80, 76, 28, fill="#F2D3BC", stroke=ink, stroke_width="3"),
        p("M54 66 C64 70 86 68 100 58 C104 62 107 66 108 72 C104 50 92 44 80 44 C64 44 54 54 54 66 Z", fill="#3A2E2A"),
        c(69, 79, 8, fill="none", stroke=ink, stroke_width="2.5"),
        c(91, 79, 8, fill="none", stroke=ink, stroke_width="2.5"),
        p("M77 79 L83 79", stroke=ink, stroke_width="2.5"),
        c(69, 79, 2.4, fill=ink), c(91, 79, 2.4, fill=ink),
    ]
    if mood == "preocupada":
        b += [p("M60 69 L71 65", stroke=ink, stroke_width="2.8", stroke_linecap="round"),
              p("M100 69 L89 65", stroke=ink, stroke_width="2.8", stroke_linecap="round"),
              p("M73 95 Q80 91 87 95", fill="none", stroke=ink, stroke_width="2.8", stroke_linecap="round")]
    else:
        b.append(p("M72 92 Q80 98 88 92", fill="none", stroke=ink, stroke_width="2.8", stroke_linecap="round"))
    return svg("0 0 160 160", "".join(b), size, "Dra. Ana, asistente de orientación")


# ---------------- Bichos y animales ----------------
# estilo: "plano" (A), "kawaii" (B), "linea" (C)

def _ojos(xs, y, estilo, r=2.4):
    if estilo == "kawaii":
        out = []
        for x in xs:
            out += [c(x, y, r * 1.7, fill="#fff"), c(x + .4, y + .5, r, fill="#1E1B4B"),
                    c(x + 1.1, y - .6, r * .45, fill="#fff")]
        return "".join(out)
    if estilo == "linea":
        return "".join(c(x, y, 1.6, fill="#102A43") for x in xs)
    return "".join(c(x, y, r * .9, fill="#2B2A33") + c(x + .7, y - .7, .7, fill="#fff") for x in xs)


def _rubor(xs, y):
    return "".join(c(x, y, 2.6, fill="#FF8FA3", opacity=".8") for x in xs)


def _alerta(color="#E8694A"):
    return (c(53, 11, 9, fill=color, stroke="#fff", stroke_width="2") +
            p("M53 6.5 L53 12.5", stroke="#fff", stroke_width="2.6", stroke_linecap="round") +
            c(53, 16, 1.5, fill="#fff"))


def bicho(tipo, estilo="plano", size=56, alerta=False, fondo=None):
    L = estilo == "linea"
    ink = "#102A43" if L else "#2B2A33"

    def f(color):  # relleno o contorno según el estilo
        return {"fill": "none", "stroke": ink, "stroke_width": "2.2", "stroke_linejoin": "round"} if L else {"fill": color}

    fondos = {"arana": "#F6E3D3", "zancudo": "#E3EEF8", "abeja": "#FFF1C9", "perro": "#F3E8DC",
              "murcielago": "#ECE6F5", "vinchuca": "#E8EFE3", "arana_trigo": "#FBE3E3", "avispa": "#FFF1C9", "gato": "#EEF0F3"}
    if estilo == "kawaii":
        fondos = {"arana": "#FFE8D6", "zancudo": "#DDF3FF", "abeja": "#FFF3C4", "perro": "#FFE9DA",
                  "murcielago": "#EEE6FF", "vinchuca": "#E2F6E9", "arana_trigo": "#FFE4E6", "avispa": "#FFF3C4", "gato": "#EEF0F6"}
    bg = fondo or ("#fff" if L else fondos[tipo])
    b = [c(32, 32, 31, fill=bg, **({"stroke": "#C9D3DE", "stroke_width": "1.5"} if L else {}))]
    k = estilo == "kawaii"

    if tipo == "arana":
        leg = {"fill": "none", "stroke": ink if L else "#6B4027", "stroke_width": "2.2", "stroke_linecap": "round"}
        for d in ["M25 28 Q15 20 11 12", "M24 31 Q13 28 7 25", "M24 35 Q13 38 8 44", "M26 38 Q18 46 14 54",
                  "M39 28 Q49 20 53 12", "M40 31 Q51 28 57 25", "M40 35 Q51 38 56 44", "M38 38 Q46 46 50 54"]:
            b.append(p(d, **leg))
        b += [e(32, 43, 11 if k else 10, 11, **f("#7A4A2E")), e(32, 29, 9, 8, **f("#8A5A3B")),
              p("M32 22.5 C29.5 24.5 29.5 27.5 32 29 C34.5 27.5 34.5 24.5 32 22.5 Z",
                **({"fill": ink} if L else {"fill": "#4A2A18"}))]
        b.append(_ojos([28.5, 35.5], 31, estilo, 1.9 if k else 1.7))
    elif tipo == "zancudo":
        b += [e(37, 19, 11, 5, transform="rotate(-25 37 19)",
                **({"fill": "none", "stroke": ink, "stroke_width": "2"} if L else {"fill": "#fff", "fill_opacity": ".9", "stroke": "#94A3B8", "stroke_width": "1.2"})),
              e(45, 39, 12, 4.8, transform="rotate(22 45 39)", **f("#9CA3AF")),
              e(33, 32, 7, 6, **f("#6B7280")), c(23, 28, 6.5 if k else 6, **f("#4B5563")),
              p("M18 31 L8 38", stroke=ink, stroke_width="2", stroke_linecap="round"),
              p("M30 37 L24 50 M34 38 L32 52 M38 37 L42 50", stroke=ink if L else "#4B5563", stroke_width="1.6",
                stroke_linecap="round", fill="none")]
        b.append(_ojos([22], 27, estilo, 1.8))
    elif tipo == "abeja":
        b += [e(29, 20, 7, 10, transform="rotate(-15 29 20)",
                **({"fill": "none", "stroke": ink, "stroke_width": "2"} if L else {"fill": "#fff", "fill_opacity": ".9", "stroke": "#CBD5E1", "stroke_width": "1.2"})),
              e(39, 21, 7, 10, transform="rotate(15 39 21)",
                **({"fill": "none", "stroke": ink, "stroke_width": "2"} if L else {"fill": "#fff", "fill_opacity": ".9", "stroke": "#CBD5E1", "stroke_width": "1.2"})),
              e(35, 37, 15, 12, **f("#F4B942")),
              p("M31 25.5 Q34 37 31 48.5", fill="none", stroke=ink, stroke_width="2.4" if L else "4"),
              p("M39 26 Q42 37 39 48", fill="none", stroke=ink, stroke_width="2.4" if L else "4"),
              p("M49 35 L56 37 L49 39.5 Z", fill=ink),
              c(19, 36, 8.5 if k else 8, **({"fill": "none", "stroke": ink, "stroke_width": "2.2"} if L else {"fill": "#FFD15C" if k else "#2B2A33"}))]
        b.append(_ojos([17.5], 34.5, estilo if k or L else "kawaii", 1.6))
        if k:
            b.append(p("M15 40 Q18 42.5 21 40", fill="none", stroke="#1E1B4B", stroke_width="1.5", stroke_linecap="round"))
    elif tipo == "perro":
        b += [e(17, 30, 6.5, 12, transform="rotate(18 17 30)", **f("#8A5A3B")),
              e(47, 30, 6.5, 12, transform="rotate(-18 47 30)", **f("#8A5A3B")),
              c(32, 35, 16, **f("#C9925E")), e(32, 42, 8.5, 6.5, **f("#F1D7B8")),
              e(32, 38.5, 3.6, 2.6, fill=ink),
              p("M28.5 44 Q32 47.5 35.5 44", fill="none", stroke=ink, stroke_width="1.8", stroke_linecap="round")]
        b.append(_ojos([25.5, 38.5], 31, estilo, 2.2))
    elif tipo == "murcielago":
        b += [p("M32 30 C24 21 12 21 5 30 C10 30 12 34 12 37 C16 34 20 35 22 39 C25 36 29 37 32 41 "
                "C35 37 39 36 42 39 C44 35 48 34 52 37 C52 34 54 30 59 30 C52 21 40 21 32 30 Z", **f("#5B4B7A")),
              e(32, 35, 7.5, 9.5, **f("#4A3B66")),
              p("M27 28 L28 19 L31.5 26 Z", **f("#4A3B66")), p("M37 28 L36 19 L32.5 26 Z", **f("#4A3B66"))]
        b.append(_ojos([29, 35], 32, estilo, 1.5) if (L or k) else c(29, 32, 1.6, fill="#fff") + c(35, 32, 1.6, fill="#fff"))
    elif tipo == "arana_trigo":
        leg = {"fill": "none", "stroke": ink if L else "#1F1F24", "stroke_width": "2.4", "stroke_linecap": "round"}
        for d in ["M27 27 Q18 19 14 12", "M26 30 Q15 27 9 25", "M26 34 Q15 37 10 43", "M28 37 Q21 44 17 52",
                  "M37 27 Q46 19 50 12", "M38 30 Q49 27 55 25", "M38 34 Q49 37 54 43", "M36 37 Q43 44 47 52"]:
            b.append(p(d, **leg))
        b += [c(32, 27, 7.5, **f("#1F1F24")), c(32, 42, 13, **f("#1F1F24")),
              p("M28 38 L36 38 L32 43 Z M28 48 L36 48 L32 43 Z", fill="#E5484D")]
        b.append(_ojos([29, 35], 27, estilo, 1.6) if (L or k) else c(29, 27, 1.5, fill="#fff") + c(35, 27, 1.5, fill="#fff"))
    elif tipo == "avispa":
        ala = {"fill": "none", "stroke": ink, "stroke_width": "2"} if L else {"fill": "#fff", "fill_opacity": ".9", "stroke": "#CBD5E1", "stroke_width": "1.2"}
        b += [e(24, 22, 5, 9, transform="rotate(-20 24 22)", **ala), e(31, 22, 5, 9, transform="rotate(15 31 22)", **ala),
              p("M31 33 C33 24 50 25 54 33 C50 42 33 42 31 33 Z", **f("#F4B942")),
              p("M38.5 27 L38.5 39.5 M45.5 28 L45.5 38.5", stroke=ink, stroke_width="2.4" if L else "3.4"),
              p("M54 31.8 L60 33 L54 34.4 Z", fill=ink),
              e(25, 33, 6, 5, **f("#2B2A33")), c(16, 32, 7 if k else 6.5, **({"fill": "none", "stroke": ink, "stroke_width": "2.2"} if L else {"fill": "#F4B942" if k else "#2B2A33"})),
              p("M24 37 L21 46 M27 37.5 L27 47", stroke=ink, stroke_width="1.6", stroke_linecap="round", fill="none")]
        b.append(_ojos([14.5], 30.5, estilo if k or L else "kawaii", 1.5))
    elif tipo == "gato":
        b += [p("M17 30 L18 12 L31 21 Z", **f("#8E959D")), p("M47 30 L46 12 L33 21 Z", **f("#8E959D")),
              c(32, 35, 16, **f("#A7ADB4")), e(32, 41.5, 7.5, 5, **f("#E9ECEF")),
              p("M29.5 38.5 L34.5 38.5 L32 41 Z", fill="#F28B9B"),
              p("M32 41 Q30 44 27.5 42.5 M32 41 Q34 44 36.5 42.5", fill="none", stroke=ink, stroke_width="1.5", stroke_linecap="round"),
              p("M14 38 L23 39.5 M14 43 L23 42 M50 38 L41 39.5 M50 43 L41 42", stroke="#6E757D", stroke_width="1.2", stroke_linecap="round")]
        b.append(_ojos([25.5, 38.5], 32, estilo, 2.1))
    if k and tipo in {"arana", "perro", "murcielago", "gato"}:
        b.append(_rubor([24, 40] if tipo != "arana" else [25, 39], 36 if tipo != "arana" else 34))
    if k and tipo == "arana_trigo":
        b.append(_rubor([25, 39], 31))
    if alerta:
        b.append(_alerta("#E5484D" if k else "#B42318" if L else "#E8694A"))
    return svg("0 0 64 64", "".join(b), size)


# ---------------- Íconos de línea ----------------

def icono(nombre, size=20, color="currentColor", sw="2"):
    rutas = {
        "camara": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"></path><circle cx="12" cy="13" r="3.5"></circle>',
        "galeria": '<rect x="4" y="4" width="16" height="16" rx="3"></rect><circle cx="9" cy="9" r="1.8"></circle><path d="M20 15l-5-5-9 9"></path>',
        "telefono": '<path d="M6 3h3l2 5-2 1.5a11 11 0 0 0 5.5 5.5L16 13l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"></path>',
        "check": '<path d="M5 12.5l4.5 4.5L19 7.5"></path>',
        "x": '<path d="M6 6l12 12M18 6L6 18"></path>',
        "alerta": '<path d="M12 4l9 16H3z"></path><path d="M12 10v4M12 17v.5"></path>',
        "pin": '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"></path><circle cx="12" cy="9" r="2.5"></circle>',
        "sol": '<circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"></path>',
        "regla": '<rect x="3" y="8" width="18" height="8" rx="1.5"></rect><path d="M7 8v3M11 8v4M15 8v3M19 8v4"></path>',
        "enfoque": '<path d="M4 9V5h4M16 5h4v4M20 15v4h-4M8 19H4v-4"></path><circle cx="12" cy="12" r="3"></circle>',
        "lapiz": '<path d="M4 20l4-1 11-11-3-3L5 16z"></path><path d="M14 6l3 3"></path>',
        "agua": '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"></path>',
        "frasco": '<rect x="7" y="7" width="10" height="13" rx="2"></rect><path d="M8 4h8v3H8z"></path>',
        "flecha": '<path d="M5 12h14M13 6l6 6-6 6"></path>',
        "escudo": '<path d="M12 3l7 3v6c0 4.5-3 8-7 9-4-1-7-4.5-7-9V6z"></path><path d="M9 12l2 2 4-4"></path>',
        "enviar": '<path d="M4 12l16-8-6 16-3-7z"></path>',
        "calendario": '<rect x="4" y="5" width="16" height="15" rx="2"></rect><path d="M4 10h16M9 3v4M15 3v4"></path>',
        "comparar": '<rect x="3" y="6" width="8" height="12" rx="1.5"></rect><rect x="13" y="6" width="8" height="12" rx="1.5"></rect>',
        "lupa": '<circle cx="10.5" cy="10.5" r="6"></circle><path d="M15 15l5.5 5.5"></path>',
    }
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
            f'style="display: block; flex: none">{rutas[nombre]}</svg>')


# ---------------- Avatar humano personalizable ----------------
PELOS = ("corto", "largo", "rizado", "mono", "rapado")
ACCESORIOS = ("ninguno", "sombrero", "lentes", "estetoscopio")

_ATRAS = {
    "largo": p("M46 78 C40 118 44 140 52 146 L108 146 C116 140 120 118 114 78 Z", fill="$PELO"),
    "rizado": "".join(c(x, y, r, fill="$PELO") for x, y, r in
                      [(48, 70, 12), (52, 52, 13), (66, 40, 14), (82, 36, 14), (98, 40, 14), (110, 52, 13),
                       (114, 70, 12), (46, 88, 10), (114, 88, 10)]),
    "mono": c(80, 34, 15, fill="$PELO"),
}
_FRENTE = {
    "corto": p("M48 76 C46 52 62 42 80 42 C98 42 114 52 112 76 C106 64 96 58 80 58 C64 58 54 64 48 76 Z", fill="$PELO"),
    "largo": p("M48 82 C46 52 62 42 80 42 C98 42 114 52 112 82 C108 66 98 56 84 56 C78 64 64 68 50 72 Z", fill="$PELO"),
    "rizado": "".join(c(x, y, r, fill="$PELO") for x, y, r in
                      [(58, 54, 10), (70, 48, 11), (84, 47, 11), (97, 51, 10), (106, 60, 8), (53, 63, 8)]),
    "mono": p("M49 74 C48 52 63 44 80 44 C97 44 112 52 111 74 C104 62 94 56 80 56 C66 56 56 62 49 74 Z", fill="$PELO"),
    "rapado": p("M50 70 C50 52 64 46 80 46 C96 46 110 52 110 70 C102 62 92 60 80 60 C68 60 58 62 50 70 Z",
                fill="$PELO", opacity=".45"),
}
_ACC = {
    "estetoscopio": p("M62 114 Q62 138 80 140 Q98 138 98 114", fill="none", stroke="#FFD15C", stroke_width="4.5",
                      stroke_linecap="round") + c(80, 142, 6, fill="#FFD15C", stroke="#2B2A33", stroke_width="2.5"),
    "lentes": c(68, 82, 9.5, fill="#FFFFFF", fill_opacity=".18", stroke="#2B2A33", stroke_width="3") +
              c(92, 82, 9.5, fill="#FFFFFF", fill_opacity=".18", stroke="#2B2A33", stroke_width="3") +
              p("M77.5 82 L82.5 82", stroke="#2B2A33", stroke_width="3"),
    "sombrero": e(80, 50, 47, 9, fill="#E2BC7E") +
                p("M54 50 C54 28 66 18 80 18 C94 18 106 28 106 50 Z", fill="#F1D7A4") +
                '<rect x="54" y="39" width="52" height="8" fill="#1F6F6A"></rect>',
}


def humano(size=150, piel="#C68B63", pelo="rizado", color_pelo="#2E211C", accesorio="estetoscopio",
           ropa="#1F6F6A", fondo="#DDEFEA", mood="feliz", huecos=None, label="Avatar del guía"):
    """Avatar humano. Con `huecos` devuelve marcado con {{...}} para el creador interactivo."""
    h = huecos or {}
    piel_v, pelo_v, ropa_v = h.get("piel", piel), h.get("pelo", color_pelo), h.get("ropa", ropa)

    def disp(kind, nombre, activo):
        if huecos:
            return huecos["disp"](kind, nombre)
        return "inline" if activo else "none"

    ink = "#2B2A33"
    atras = "".join(f'<g display="{disp("pelo", s, s == pelo)}">{_ATRAS[s].replace("$PELO", pelo_v)}</g>'
                    for s in _ATRAS)
    frente = "".join(f'<g display="{disp("pelo", s, s == pelo)}">{_FRENTE[s].replace("$PELO", pelo_v)}</g>'
                     for s in _FRENTE)
    acc = {k: f'<g display="{disp("acc", k, k == accesorio)}">{v}</g>' for k, v in _ACC.items()}
    b = [c(80, 80, 80, fill=fondo),
         p("M36 160 C38 128 58 114 80 114 C102 114 122 128 124 160 Z", fill=ropa_v),
         p("M68 116 L80 130 L92 116", fill="none", stroke="#FFFFFF", stroke_width="4", stroke_linejoin="round"),
         acc["estetoscopio"],
         f'<rect x="72" y="98" width="16" height="20" rx="6" fill="{piel_v}"></rect>',
         '<rect x="72" y="98" width="16" height="9" fill="#000000" fill-opacity=".1"></rect>',
         atras, c(48, 82, 6, fill=piel_v), c(112, 82, 6, fill=piel_v), c(80, 78, 32, fill=piel_v), frente,
         c(68, 82, 4.2, fill=ink), c(92, 82, 4.2, fill=ink),
         c(69.5, 80.5, 1.4, fill="#fff"), c(93.5, 80.5, 1.4, fill="#fff"),
         c(61, 93, 5, fill="#E8694A", opacity=".3"), c(99, 93, 5, fill="#E8694A", opacity=".3")]
    if mood == "preocupada":
        b += [p("M61 75 L72 71", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M99 75 L88 71", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M72 100 Q80 96 88 100", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round")]
    else:
        b += [p("M61 72 Q67 68 73 72", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M87 72 Q93 68 99 72", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round"),
              p("M70 96 Q80 106 90 96", fill="none", stroke=ink, stroke_width="3", stroke_linecap="round")]
    b += [acc["lentes"], acc["sombrero"]]
    return svg("0 0 160 160", "".join(b), size, label)


def _estetoscopio_animal():
    return (p("M58 118 Q58 140 80 142 Q102 140 102 118", fill="none", stroke="#FFD15C", stroke_width="4.5",
              stroke_linecap="round") + c(80, 144, 6.5, fill="#FFD15C", stroke="#2B2A33", stroke_width="2.5"))


def _cara_mood(mood, y_ojo, xs=(64, 96), ink="#2B2A33"):
    if mood == "preocupada":
        return (p(f"M{xs[0]-9} {y_ojo-10} L{xs[0]+3} {y_ojo-15}", stroke=ink, stroke_width="3", stroke_linecap="round") +
                p(f"M{xs[1]+9} {y_ojo-10} L{xs[1]-3} {y_ojo-15}", stroke=ink, stroke_width="3", stroke_linecap="round"))
    return ""


def perro_guia(size=150, mood="feliz"):
    """Toby, el perro guía."""
    ink = "#2B2A33"
    boca = ("M72 106 Q80 101 88 106" if mood == "preocupada" else "M70 102 Q80 112 90 102")
    b = [c(80, 80, 80, fill="#FFEBD6"),
         p("M36 160 C38 132 58 118 80 118 C102 118 122 132 124 160 Z", fill="#D9A066"),
         p("M54 114 L106 114 L80 138 Z", fill="#1F6F6A"),
         _estetoscopio_animal(),
         e(42, 74, 13, 26, transform="rotate(18 42 74)", fill="#8A5A3B"),
         e(118, 74, 13, 26, transform="rotate(-18 118 74)", fill="#8A5A3B"),
         c(80, 80, 40, fill="#D9A066"),
         e(97, 74, 13, 14, fill="#B9783F"),
         e(80, 98, 22, 16, fill="#F6DFC1"),
         e(80, 90, 8, 6, fill=ink), c(77, 88, 1.8, fill="#fff"),
         p(boca, fill="none", stroke=ink, stroke_width="3", stroke_linecap="round")]
    if mood != "preocupada":
        b.append(p("M76 106 Q80 116 84 106 Z", fill="#F28B9B"))
    for x in (64, 96):
        b += [c(x, 76, 7, fill="#fff"), c(x + .5, 77, 4.3, fill=ink), c(x + 1.7, 75.3, 1.6, fill="#fff")]
    b.append(_cara_mood(mood, 76))
    return svg("0 0 160 160", "".join(b), size, "Toby, el perro guía")


def gato_guia(size=150, mood="feliz"):
    """Michi, la gata guía."""
    ink = "#2B2A33"
    b = [c(80, 80, 80, fill="#ECE6F7"),
         p("M36 160 C38 132 58 118 80 118 C102 118 122 132 124 160 Z", fill="#A7ADB4"),
         p("M58 116 Q80 126 102 116 L102 122 Q80 132 58 122 Z", fill="#1F6F6A"),
         _estetoscopio_animal(),
         p("M44 66 L50 24 L78 46 Z", fill="#8E959D"), p("M116 66 L110 24 L82 46 Z", fill="#8E959D"),
         p("M51 56 L54 34 L69 47 Z", fill="#F6B8C4"), p("M109 56 L106 34 L91 47 Z", fill="#F6B8C4"),
         e(80, 84, 44, 38, fill="#A7ADB4"),
         p("M72 50 L74 60 M80 48 L80 59 M88 50 L86 60", stroke="#6E757D", stroke_width="3.5", stroke_linecap="round"),
         p("M75 96 L85 96 L80 101 Z", fill="#F28B9B"),
         p("M80 101 Q76 107 70 104 M80 101 Q84 107 90 104", fill="none", stroke=ink, stroke_width="2.5",
           stroke_linecap="round") if mood != "preocupada" else
         p("M73 108 Q80 103 87 108", fill="none", stroke=ink, stroke_width="2.5", stroke_linecap="round"),
         p("M42 94 L62 97 M42 102 L62 101 M118 94 L98 97 M118 102 L98 101", stroke="#6E757D", stroke_width="2",
           stroke_linecap="round")]
    for x in (64, 96):
        b += [e(x, 82, 8, 9, fill="#fff"), e(x, 83, 5.5, 6.5, fill="#3FA36B"), e(x, 83, 2, 5, fill=ink),
              c(x + 2, 80, 1.6, fill="#fff")]
    b.append(_cara_mood(mood, 82))
    return svg("0 0 160 160", "".join(b), size, "Michi, la gata guía")


# ---------------- Animales para "Identificar un animal" ----------------
INK = "#2B2A33"
FONDOS = {"vinchuca": "#E2F6E9", "escorpion": "#FFF1D6", "garrapata": "#FBE7DC", "arana_tigre": "#EEF0F3",
          "pollito": "#F3E8DC", "cuncuna": "#E6F4D9", "hormiga": "#FDE8E4", "aedes": "#E3EEF8",
          "chinche": "#F8E5DF", "mosca": "#E9EEF2", "arana_jardin": "#FFF3D6"}


def _patas(rutas, color, ancho="2.2"):
    return "".join(p(d, fill="none", stroke=color, stroke_width=ancho, stroke_linecap="round") for d in rutas)


def bicho2(tipo, size=64, alerta=False):
    b = [c(32, 32, 31, fill=FONDOS[tipo])]
    if tipo == "vinchuca":
        b.append(_patas(["M26 30 L15 24", "M26 36 L13 38", "M27 42 L17 51", "M38 30 L49 24", "M38 36 L51 38",
                         "M37 42 L47 51", "M29 15 L23 6", "M35 15 L41 6"], "#3A2A20", "1.8"))
        b += [p("M32 18 C42 20 45 34 43 44 C41 52 36 55 32 55 C28 55 23 52 21 44 C19 34 22 20 32 18 Z", fill="#3F2B1F"),
              p("M22 30 L19 33 L22 36 L19 39 L22 42 L20 45 M42 30 L45 33 L42 36 L45 39 L42 42 L44 45",
                fill="none", stroke="#F2A13B", stroke_width="2.6", stroke_linejoin="round"),
              p("M32 22 C35 26 35 40 32 50 C29 40 29 26 32 22 Z", fill="#5A4030"),
              e(32, 15, 5, 7, fill="#4A3426")]
        b.append(_ojos([29.5, 34.5], 14, "kawaii", 1.3))
    elif tipo == "escorpion":
        b.append(_patas(["M27 38 L19 44", "M28 42 L21 50", "M37 38 L45 44", "M36 42 L43 50"], "#B9822F", "2"))
        b += [p("M24 30 L14 22 M40 30 L50 22", fill="none", stroke="#C7913A", stroke_width="3", stroke_linecap="round"),
              e(12, 19, 5, 3.5, fill="#C7913A", transform="rotate(-35 12 19)"),
              e(52, 19, 5, 3.5, fill="#C7913A", transform="rotate(35 52 19)"),
              e(32, 38, 9, 11, fill="#D9A048"),
              p("M32 48 C32 56 42 58 46 52 C50 46 46 38 42 36", fill="none", stroke="#D9A048", stroke_width="5",
                stroke_linecap="round"),
              p("M41 35 L38 31 L43 33 Z", fill=INK)]
        b.append(_ojos([29, 35], 33, "kawaii", 1.4))
    elif tipo == "garrapata":
        b.append(_patas(["M24 30 L13 25", "M23 35 L11 35", "M24 40 L13 45", "M26 44 L18 52", "M40 30 L51 25",
                         "M41 35 L53 35", "M40 40 L51 45", "M38 44 L46 52"], "#5B3A26", "1.8"))
        b += [e(32, 38, 13, 14, fill="#8B4A2B"), e(32, 30, 9, 6, fill="#5E3220"),
              p("M28.5 26 L32 18.5 L35.5 26 Z", fill="#5E3220")]
        b.append(_ojos([28, 36], 38, "kawaii", 1.6))
    elif tipo == "arana_tigre":
        b.append(_patas(["M28 30 Q16 18 9 9", "M27 33 Q12 30 4 28", "M27 37 Q12 42 6 50", "M29 40 Q21 50 16 58",
                         "M36 30 Q48 18 55 9", "M37 33 Q52 30 60 28", "M37 37 Q52 42 58 50", "M35 40 Q43 50 48 58"],
                        "#8E8A84", "1.3"))
        b.append(_patas(["M18 22 L16 20", "M14 31 L11 31", "M14 43 L12 45", "M46 22 L48 20", "M50 31 L53 31",
                         "M50 43 L52 45"], "#F5F2EC", "1.4"))
        b += [c(32, 39, 7, fill="#A7A29A"), c(32, 31, 5.5, fill="#9A958D"),
              c(30, 38, 1.4, fill="#5E5A55"), c(34.5, 40.5, 1.4, fill="#5E5A55"), c(31, 42.5, 1.1, fill="#FFF")]
        b.append(_ojos([30, 34], 31, "kawaii", 1.1))
    elif tipo == "pollito":
        b.append(_patas(["M24 34 Q14 28 10 22", "M23 38 Q12 38 8 42", "M24 42 Q16 48 13 54", "M27 45 Q23 52 22 57",
                         "M40 34 Q50 28 54 22", "M41 38 Q52 38 56 42", "M40 42 Q48 48 51 54", "M37 45 Q41 52 42 57"],
                        "#6B4A33", "3.6"))
        b += [c(32, 44, 12, fill="#8A6244"), c(32, 31, 10, fill="#9C7252")]
        b.append("".join(p(f"M{x} {y} l{dx} {dy}", stroke="#C9A27E", stroke_width="1.2", stroke_linecap="round")
                         for x, y, dx, dy in [(22, 40, -2, -1), (24, 50, -2, 1), (42, 40, 2, -1), (40, 50, 2, 1),
                                              (32, 56, 0, 2), (24, 26, -2, -1), (40, 26, 2, -1)]))
        b.append(_ojos([28, 36], 31, "kawaii", 1.8))
        b.append(_rubor([25, 39], 35))
    elif tipo == "cuncuna":
        cuerpo = [(14, 38), (21, 36), (28, 35), (35, 36), (42, 38)]
        for i, (x, y) in enumerate(cuerpo):
            b.append(_patas([f"M{x} {y - 6} l-2 -6", f"M{x} {y - 6} l2 -6", f"M{x - 5} {y - 3} l-4 -3"], "#7A5A1F", "1.3"))
            b.append(c(x, y, 6.5, fill="#7FA23A" if i % 2 else "#93B84A"))
        b += [c(49, 34, 7.5, fill="#93B84A")]
        b.append(_ojos([47, 52], 33, "kawaii", 1.4))
        b.append(_rubor([46, 53], 38))
    elif tipo == "hormiga":
        b.append(_patas(["M30 34 L22 26", "M31 36 L20 38", "M30 38 L23 48", "M34 34 L42 26", "M33 36 L44 38",
                         "M34 38 L41 48", "M17 22 L11 14", "M21 21 L20 12"], "#3B2420", "1.7"))
        b += [e(45, 42, 10, 8, fill="#7A2E22"), e(32, 36, 6, 5, fill="#8C3A2A"), c(20, 27, 7.5, fill="#9C4430")]
        b.append(_ojos([18, 23], 26, "kawaii", 1.3))
    elif tipo == "aedes":
        b += [e(37, 19, 11, 5, transform="rotate(-25 37 19)", fill="#fff", fill_opacity=".9", stroke="#94A3B8",
                stroke_width="1.2"),
              e(45, 39, 12, 4.8, transform="rotate(22 45 39)", fill="#22252B"),
              p("M38 36 L39.5 40 M44 38 L45 42.5 M50 40.5 L50.5 44.5", stroke="#FFF", stroke_width="1.6",
                stroke_linecap="round"),
              e(33, 32, 7, 6, fill="#1B1E24"), p("M30 29 Q33 27 36 29", fill="none", stroke="#FFF", stroke_width="1.4"),
              c(23, 28, 6.5, fill="#2A2D33"),
              p("M18 31 L8 38", stroke=INK, stroke_width="2", stroke_linecap="round")]
        for d in ["M30 37 L24 50", "M34 38 L32 52", "M38 37 L42 50"]:
            b.append(p(d, stroke="#1B1E24", stroke_width="1.8", stroke_linecap="round", fill="none"))
            b.append(p(d, stroke="#FFF", stroke_width="1.8", stroke_dasharray="2 3", stroke_linecap="butt", fill="none"))
        b.append(_ojos([22], 27, "kawaii", 1.8))
    elif tipo == "chinche":
        b.append(_patas(["M24 32 L15 27", "M23 38 L13 40", "M25 44 L17 51", "M40 32 L49 27", "M41 38 L51 40",
                         "M39 44 L47 51", "M29 20 L25 12", "M35 20 L39 12"], "#5A3020", "1.7"))
        b += [e(32, 38, 12, 13, fill="#A0522D"), p("M32 27 L32 50", stroke="#7E3E22", stroke_width="1.3"),
              e(32, 24, 6, 4.5, fill="#7E3E22")]
        b.append(_ojos([28, 36], 37, "kawaii", 1.5))
    elif tipo == "arana_jardin":
        b.append(_patas(["M27 30 Q17 22 12 14", "M26 33 Q14 31 8 29", "M26 37 Q15 41 10 48", "M28 40 Q21 48 18 55",
                         "M37 30 Q47 22 52 14", "M38 33 Q50 31 56 29", "M38 37 Q49 41 54 48", "M36 40 Q43 48 46 55"],
                        "#7A5A3A", "2"))
        b += [e(32, 43, 11, 10, fill="#E9B949"), p("M32 35 L32 51 M25 40 Q32 44 39 40 M26 46 Q32 49 38 46",
                                                   fill="none", stroke="#8A5A1F", stroke_width="1.6"),
              c(32, 29, 6.5, fill="#9A7350")]
        b.append(_ojos([29.5, 34.5], 29, "kawaii", 1.3))
        b.append(_rubor([26, 38], 44))
    elif tipo == "mosca":
        b += [e(22, 22, 7, 12, transform="rotate(-30 22 22)", fill="#fff", fill_opacity=".85", stroke="#94A3B8",
                stroke_width="1.2"),
              e(42, 22, 7, 12, transform="rotate(30 42 22)", fill="#fff", fill_opacity=".85", stroke="#94A3B8",
                stroke_width="1.2"),
              e(32, 40, 9, 12, fill="#6B7280"), p("M24 40 L40 40 M25 45 L39 45", stroke="#4B5563", stroke_width="1.6"),
              c(32, 26, 8, fill="#4B5563"), c(27, 25, 4, fill="#7A3B2E"), c(37, 25, 4, fill="#7A3B2E")]
        b.append(_patas(["M25 38 L17 44", "M24 44 L18 52", "M39 38 L47 44", "M40 44 L46 52"], "#4B5563", "1.6"))
        b.append(c(28, 24.5, 1, fill="#fff") + c(38, 24.5, 1, fill="#fff"))
    if alerta:
        b.append(_alerta("#E5484D"))
    return svg("0 0 64 64", "".join(b), size)

