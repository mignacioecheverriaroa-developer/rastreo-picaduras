"""Triage determinístico y combinación con el análisis de la IA.

Principio de diseño: las reglas de síntomas son la red de seguridad. La IA puede SUBIR la
urgencia, nunca bajarla. Ante duda, falta de análisis o imagen pobre, se sube el piso.
Estas reglas deben ser validadas por un profesional de la salud antes de uso comercial.
"""
import re

from app import catalogo
from app.schemas import (AnalisisIA, ComparacionIA, Motivo, Resultado, SeguimientoEntrada, Sintomas, Urgencia,
                         mayor_urgencia)

U = Urgencia

TEXTOS = {
    U.EMERGENCIA: ("Emergencia: llama al 131 ahora",
                   "Llama al SAMU (131) o acude de inmediato al servicio de urgencia más cercano. No esperes."),
    U.URGENCIA: ("Acude hoy a un servicio de urgencia",
                 "Ve hoy a un servicio de urgencia para que un médico te evalúe. Si aparece un signo de "
                 "alarma, llama al 131."),
    U.CONSULTA_24H: ("Consulta a un médico dentro de 24 horas",
                     "Pide atención médica dentro de las próximas 24 horas. Si la lesión empeora o aparece "
                     "un signo de alarma, acude a urgencia."),
    U.CONSULTA_MEDICA: ("Consulta a un médico para confirmar",
                        "Esta orientación no reemplaza una evaluación profesional. Consulta a un médico; si "
                        "aparece un signo de alarma, acude a urgencia."),
}

AVISO = ("Rastreo de Picaduras entrega una orientación automática: no es un diagnóstico ni un dispositivo médico. "
         "La evaluación y el tratamiento corresponden siempre a un profesional de la salud.")

# ---------------------------------------------------------------------------------------------
# Cuidados mientras se consulta. Cada texto cita su fuente (ver docs/fuentes_clinicas.md).
# Solo medidas generales de primeros auxilios publicadas por fuentes oficiales o académicas.
# ---------------------------------------------------------------------------------------------
FUENTES = {
    "F1": ("MINSAL, Guía para el Manejo de Mordedura de Araña de los Rincones (2016)",
           "https://postgrados.umayor.cl/wp-content/uploads/2020/02/Guía-para-el-Manejo-de-Mordedura-de-Araña-de-los-Rincones-Loxosceles-laeta.pdf"),
    "F3": ("IST, Prevención de mordeduras y tratamiento a seguir", "https://ist.cl/wp-content/uploads/2023/08/Prevencion-de-Mordeduras.pdf"),
    "F4": ("Toxicólogo F. Torres (UNAB) sobre mordedura de culebras chilenas (2026)",
           "https://g5noticias.cl/2026/10/24/culebras-chilenas-que-especies-pueden-inocular-veneno-y-que-hacer-si-una-te-muerde/"),
    "F5": ("Servicio Andaluz de Salud, protocolo de picaduras",
           "https://www.sspa.juntadeandalucia.es/servicioandaluzdesalud/sites/default/files/sincfiles/wsas-media-mediafile_sasdocumento/2020/PICADURAS.pdf"),
    "F9": ("MINSAL, Día Mundial de la Rabia: rabia en murciélagos",
           "https://www.minsal.cl/dia-mundial-de-la-rabia-autoridades-alertan-su-presencia-en-murcielagos-y-refuerzan-vacunacion-en-animales-de-compania/"),
}

ARANAS = {"arana_rincon", "arana_trigo", "otra_arana"}
HIMENOPTEROS = {"abeja", "avispa"}
MAMIFEROS = {"mordedura_perro", "mordedura_gato", "mordedura_roedor", "mordedura_otro_animal", "mordedura_murcielago"}

NO_HACER_BASE = [
    "No cortes, succiones, quemes ni apliques torniquetes.",
    "No apliques remedios caseros, cremas ni productos químicos sin indicación médica.",
    "No tomes medicamentos por tu cuenta para esta lesión sin indicación médica.",
    "No revientes ampollas.",
    "No manipules murciélagos ni culebras, aunque parezcan muertos.",
]


def _contexto(s: Sintomas, a: AnalisisIA | None, extra: set[str] = frozenset()) -> set[str]:
    """Causas a considerar para los cuidados: lo que vio el usuario y lo que la IA no descarta."""
    ctx = {s.animal_visto} | set(extra)
    if a:
        ctx |= {c.causa for c in a.causas_posibles if c.probabilidad in {"alta", "media"} or c.causa == "arana_rincon"}
    return ctx


def cuidados_por_contexto(s: Sintomas, a: AnalisisIA | None,
                          extra: set[str] = frozenset()) -> tuple[list[str], list[str], list[str]]:
    """Devuelve (cuidados, no_hacer, ids de fuentes usadas)."""
    ctx = _contexto(s, a, extra)
    c: list[str] = []
    f: set[str] = {"F1"}

    if ctx & MAMIFEROS:
        c.append("Lava la herida con abundante agua corriente y jabón durante al menos 10 minutos.")
        f.add("F3")
    else:
        c.append("Lava suavemente la zona con agua y jabón.")

    if ctx & ARANAS:
        c += ["Aplica frío local: hielo envuelto en un paño, nunca directo sobre la piel.",
              "Deja en reposo y eleva la extremidad afectada.",
              "Si la araña está viva, guárdala en un recipiente con tapa y un algodón humedecido; si está "
              "muerta, en un recipiente seco. Llévala a la consulta.",
              "Vigila las próximas 48 horas: fiebre, orina oscura o roja, o piel amarilla son una emergencia (131)."]
    if ctx & HIMENOPTEROS:
        c += ["Si quedó el aguijón, retíralo raspando suavemente con el borde de una tarjeta, sin pinzas y sin apretar.",
              "Aplica frío local envuelto en un paño."]
        f.add("F5")
    if "mordedura_culebra" in ctx:
        c.append("Retira anillos y pulseras, limita el movimiento de la extremidad y no intentes capturar la culebra.")
        f.add("F4")
    if "mordedura_murcielago" in ctx:
        c.append("No toques ni intentes atrapar al murciélago.")
        f.add("F9")
    if ctx & (MAMIFEROS - {"mordedura_murcielago"}):
        c.append("Si sabes de quién es el animal, averigua si tiene su vacuna antirrábica al día: te lo preguntarán.")
    if not ctx & (ARANAS | HIMENOPTEROS | MAMIFEROS | {"mordedura_culebra"}):
        c += ["Si hay dolor o hinchazón, aplica frío local envuelto en un paño, nunca directo sobre la piel.",
              "Si atrapaste al bicho sin riesgo, llévalo en un frasco cerrado a la consulta."]

    c.append("Marca con un lápiz el borde de la lesión y anota la hora: así sabrás si está creciendo.")
    if s.zona == "brazo_mano" and "mordedura_culebra" not in ctx:
        c.append("Retira anillos y pulseras por si la mano se hincha.")
    c.append("Mantén la calma y acude al centro de salud que te indicamos.")

    no_hacer = list(NO_HACER_BASE)
    if ctx & ARANAS:
        no_hacer.insert(0, "No aplastes la araña: dificulta identificarla.")
    return c, no_hacer, sorted(f)


# Filtro de seguridad: la app nunca indica medicamentos ni dosis, aunque la IA lo intente.
_PATRON_MEDICAMENTO = re.compile(
    r"\b(\d+\s?(mg|ml|g)\b|dosis|comprimid|pastilla|antibi[oó]tic|corticoid|antihistam[ií]n|"
    r"ibuprofeno|paracetamol|aspirina|diclofenaco|prednison|tome\s|toma\s)", re.IGNORECASE)

_ANIMALES_URGENTES = {
    "arana_rincon": "Viste una posible araña de rincón: su mordedura requiere evaluación médica el mismo día.",
    "arana_trigo": "Viste una posible araña del trigo (viuda negra): requiere evaluación médica el mismo día.",
    "mordedura_murcielago": "Hubo contacto con un murciélago: en Chile son reservorio de rabia y se debe "
                            "evaluar vacunación aunque no se vea herida.",
    "mordedura_culebra": "Mordedura de culebra: el edema puede progresar y requiere evaluación médica.",
    "mordedura_perro": "Las mordeduras de mamíferos requieren evaluación de la herida y del riesgo de rabia.",
    "mordedura_gato": "Las mordeduras de mamíferos requieren evaluación de la herida y del riesgo de rabia.",
    "mordedura_roedor": "Las mordeduras de mamíferos requieren evaluación de la herida y del riesgo infeccioso.",
    "mordedura_otro_animal": "Las mordeduras de animales requieren evaluación de la herida y del riesgo de rabia.",
}
_ANIMALES_24H = {
    "vinchuca": "La vinchuca puede transmitir la enfermedad de Chagas: un médico debe indicar si corresponde examen.",
    "garrapata": "Una garrapata debe retirarse completa y la zona controlarse.",
    "escorpion": "Picadura de escorpión: conviene control médico si el dolor no cede.",
    "fragata_portuguesa": "El contacto con fragata portuguesa puede dar dolor intenso y reacciones generales.",
}
_SIGNOS_CLAVE_LOXOSCELES = ("placa_livedoide", "halo_palido_isquemico",
                            "centro_violaceo_o_necrotico", "ampolla_o_vesicula")


def evaluar_sintomas(s: Sintomas) -> list[Motivo]:
    """Reglas explícitas y auditables. Cada regla agrega un motivo con su nivel."""
    m: list[Motivo] = []
    sx = set(s.sintomas)

    def add(nivel: Urgencia, texto: str) -> None:
        m.append(Motivo(urgencia=nivel, texto=texto, origen="sintomas"))

    # --- Riesgo vital ---
    if sx & {"dificultad_respirar", "hinchazon_cara", "desmayo_confusion"}:
        add(U.EMERGENCIA, "Reportas síntomas que pueden indicar una reacción alérgica grave o compromiso general.")
    if sx & {"orina_oscura", "piel_amarilla"}:
        add(U.EMERGENCIA, "Orina oscura o piel amarilla pueden indicar compromiso de todo el organismo "
                          "(por ejemplo, loxoscelismo cutáneo-visceral).")
    if "calambres_rigidez" in sx and ("sudoracion_palpitaciones" in sx or s.animal_visto == "arana_trigo"):
        add(U.EMERGENCIA, "Calambres que se extienden con sudoración pueden corresponder a mordedura de araña del trigo.")
    if s.zona == "boca_garganta":
        add(U.EMERGENCIA, "Una picadura o lesión dentro de la boca o garganta puede dificultar la respiración.")
    if s.cantidad == "muchas" and s.animal_visto in {"abeja", "avispa"}:
        add(U.EMERGENCIA, "Muchas picaduras de abeja o avispa pueden causar una reacción grave.")

    # --- Urgencia (mismo día) ---
    if s.animal_visto in _ANIMALES_URGENTES:
        add(U.URGENCIA, _ANIMALES_URGENTES[s.animal_visto])
    if s.animal_visto == "arana_rincon" and (s.edad == "menor_5" or s.zona == "cabeza_cara"):
        add(U.URGENCIA, "En niños y en mordeduras en la cabeza el cuadro puede ser más grave: no esperes.")
    if sx & {"mancha_violacea", "halo_palido"}:
        add(U.URGENCIA, "Una mancha violácea o una zona pálida alrededor pueden ser signos de mordedura de araña "
                        "de rincón y deben ser evaluados hoy.")
    if "ampolla" in sx and "ardor_quemazon" in sx:
        add(U.URGENCIA, "Ampolla con dolor tipo ardor es un patrón que requiere descartar araña de rincón.")
    if "calambres_rigidez" in sx:
        add(U.URGENCIA, "Calambres o rigidez muscular después de una picadura requieren evaluación hoy.")
    if sx & {"vomitos", "sangrado", "ronchas_lejos"}:
        add(U.URGENCIA, "Reportas síntomas que afectan más allá de la zona de la lesión.")
    if "fiebre" in sx and sx & {"lesion_crece", "calor_pus"}:
        add(U.URGENCIA, "Fiebre con una lesión que crece o tiene pus puede indicar una infección que avanza.")
    if "fiebre" in sx and s.region in catalogo.REGIONES_CON_AEDES:
        add(U.URGENCIA, "Fiebre después de picaduras en una zona con presencia de Aedes aegypti requiere "
                        "descartar dengue.")
    if s.dolor == "intenso" and s.dolor_aumenta:
        add(U.URGENCIA, "El dolor intenso que va en aumento requiere evaluación hoy.")
    if "herida_abierta" in sx:
        add(U.URGENCIA, "Las heridas por mordedura deben ser evaluadas y limpiadas por un profesional.")

    # --- Consulta dentro de 24 h ---
    if s.animal_visto in _ANIMALES_24H:
        add(U.CONSULTA_24H, _ANIMALES_24H[s.animal_visto])
    if sx & {"fiebre", "lesion_crece", "calor_pus", "ampolla"}:
        add(U.CONSULTA_24H, "La lesión presenta cambios (crece, ampolla, calor o fiebre) que conviene revisar pronto.")
    if s.dolor == "intenso" or s.dolor_aumenta:
        add(U.CONSULTA_24H, "Dolor intenso o en aumento.")
    if "ardor_quemazon" in sx and s.tiempo_desde in {"menos_1h", "1_6h", "6_24h"}:
        add(U.CONSULTA_24H, "El dolor tipo ardor en las primeras horas debe vigilarse de cerca.")
    if s.edad == "menor_5":
        add(U.CONSULTA_24H, "En niños menores de 5 años se recomienda evaluación médica pronta.")
    if s.edad == "65_mas" or s.embarazo:
        add(U.CONSULTA_24H, "Por edad o embarazo se recomienda evaluación médica pronta.")

    return m


def motivos_de_imagen(a: AnalisisIA) -> list[Motivo]:
    """Convierte el análisis de la IA en motivos + aplica pisos de seguridad sobre la imagen."""
    m = [Motivo(urgencia=a.urgencia, texto=a.razon_urgencia, origen="imagen")]

    signos = a.signos_loxosceles
    presentes = [s for s in _SIGNOS_CLAVE_LOXOSCELES if getattr(signos, s) == "presente"]
    if presentes:
        m.append(Motivo(urgencia=U.URGENCIA, origen="seguridad",
                        texto="La imagen muestra signos que podrían ser compatibles con mordedura de araña de "
                              "rincón. Solo un médico puede confirmarlo: acude hoy."))

    for c in a.causas_posibles:
        if c.causa == "arana_rincon" and presentes:
            continue  # ya explicado por los signos visuales
        if c.causa in {"arana_rincon", "arana_trigo", "mordedura_murcielago", "mordedura_culebra"}:
            nivel = U.URGENCIA if c.probabilidad in {"alta", "media"} else U.CONSULTA_24H
            nombre = catalogo.CAUSAS_POR_ID[c.causa].nombre.lower()
            m.append(Motivo(urgencia=nivel, origen="seguridad",
                            texto=f"El análisis no descarta {nombre}; por precaución se eleva la recomendación."))

    if a.tipo_imagen == "no_valida" or a.calidad_imagen == "insuficiente" or a.confianza == "baja":
        m.append(Motivo(urgencia=U.CONSULTA_24H, origen="seguridad",
                        texto="La imagen no permitió un análisis confiable; por precaución se recomienda "
                              "evaluación médica pronta."))
    return m


def _clave(texto: str) -> str:
    """Primeras tres palabras normalizadas: detecta cuidados casi iguales ("Aplica frío local...")."""
    return " ".join(re.sub(r"[^\wáéíóúñü ]", " ", texto.lower()).split()[:3])


def _limpiar(items: list[str], limite: int) -> list[str]:
    """Quita repetidos y casi repetidos (los de fuentes oficiales van primero y se conservan) y
    cualquier mención de medicamentos o dosis."""
    vistos, salida = set(), []
    for item in items:
        t = item.strip()
        if t and _clave(t) not in vistos and not _PATRON_MEDICAMENTO.search(t):
            vistos.add(_clave(t))
            salida.append(t)
    return salida[:limite]


def construir_resultado(sintomas: Sintomas, analisis: AnalisisIA | None, ia_autorizada: bool = True,
                        sin_suscripcion: bool = False) -> Resultado:
    motivos = evaluar_sintomas(sintomas)
    concluyente = analisis is not None

    if analisis is None:
        if sin_suscripcion:
            texto = ("El análisis de la foto con IA es parte del Plan con IA. Sin él, por precaución se recomienda "
                     "evaluación médica pronta.")
        elif ia_autorizada:
            texto = ("No fue posible analizar la imagen en este momento; por precaución se recomienda evaluación "
                     "médica pronta.")
        else:
            texto = ("Elegiste no usar el análisis de la foto con IA. Sin él, por precaución se recomienda "
                     "evaluación médica pronta.")
        motivos.append(Motivo(urgencia=U.CONSULTA_24H, origen="seguridad", texto=texto))
    else:
        motivos += motivos_de_imagen(analisis)
        concluyente = (analisis.tipo_imagen != "no_valida" and analisis.calidad_imagen != "insuficiente"
                       and analisis.confianza != "baja")

    nivel = mayor_urgencia(U.CONSULTA_MEDICA, *(mo.urgencia for mo in motivos))
    motivos.sort(key=lambda mo: mo.urgencia.rango, reverse=True)
    titulo, accion = TEXTOS[nivel]

    cuidados, no_hacer, fuentes = cuidados_por_contexto(sintomas, analisis)
    cuidados += analisis.primeros_cuidados if analisis else []
    no_hacer += analisis.no_hacer if analisis else []

    return Resultado(
        urgencia=nivel,
        titulo=titulo,
        accion=accion,
        motivos=motivos,
        analisis_ia_disponible=analisis is not None,
        ia_autorizada=ia_autorizada,
        ia_requiere_suscripcion=sin_suscripcion and analisis is None,
        concluyente=concluyente,
        hallazgos_visuales=analisis.hallazgos_visuales if analisis else [],
        signos_loxosceles=analisis.signos_loxosceles if analisis else None,
        identificacion_animal=analisis.identificacion_animal if analisis else "",
        causas_posibles=[
            {"id": c.causa, "nombre": catalogo.CAUSAS_POR_ID[c.causa].nombre,
             "probabilidad": c.probabilidad, "fundamento": c.fundamento}
            for c in (analisis.causas_posibles if analisis else [])
        ],
        primeros_cuidados=_limpiar(cuidados, 10),
        no_hacer=_limpiar(no_hacer, 8),
        fuentes=[{"nombre": FUENTES[i][0], "url": FUENTES[i][1]} for i in fuentes],
        contactos=list(catalogo.CONTACTOS),
        aviso=AVISO,
    )


# ------------------------------------------------------------------ Seguimiento

TEXTO_TAMANO = {"crecio": "Creció", "igual": "Igual", "disminuyo": "Disminuyó", "no_evaluable": "No se pudo comparar"}
TEXTO_COLOR = {"oscurecio": "Se oscureció", "igual": "Igual", "aclaro": "Se aclaró", "no_evaluable": "No se pudo comparar"}
TEXTO_MARCA = {"si": "La sobrepasa", "no": "No la sobrepasa", "no_visible": "No se ve la marca"}


def construir_resultado_seguimiento(sintomas: Sintomas, entrada: SeguimientoEntrada, comp: ComparacionIA | None,
                                    urgencia_previa: Urgencia, causas_previas: set[str], ia_autorizada: bool,
                                    con_fotos: bool) -> Resultado:
    """Control a las 12-24 h (F1 pide vigilar 24-48 h). La urgencia nunca baja respecto de la revisión anterior:
    una aparente mejoría la confirma un profesional, no la app."""
    motivos = evaluar_sintomas(sintomas)
    motivos.append(Motivo(urgencia=urgencia_previa, origen="seguridad",
                          texto="La recomendación de tu revisión anterior se mantiene como mínimo."))
    if entrada.paso_marca == "si":
        motivos.append(Motivo(urgencia=U.URGENCIA, origen="sintomas",
                              texto="La zona roja pasó la marca de lápiz: la lesión está creciendo."))
    if entrada.como_la_ve == "peor":
        motivos.append(Motivo(urgencia=U.CONSULTA_24H, origen="sintomas", texto="Sientes que la lesión está peor."))

    concluyente = comp is not None
    if comp is None:
        texto = ("Sin fotos nuevas analizadas, la comparación se basa en lo que me contaste." if not (ia_autorizada and con_fotos)
                 else "No fue posible comparar las fotos en este momento; por precaución se mantiene la evaluación médica pronta.")
        motivos.append(Motivo(urgencia=U.CONSULTA_24H, origen="seguridad", texto=texto))
    else:
        motivos.append(Motivo(urgencia=comp.urgencia, texto=comp.razon_urgencia, origen="imagen"))
        if comp.tamano == "crecio" or comp.color == "oscurecio" or comp.supera_marca == "si":
            motivos.append(Motivo(urgencia=U.URGENCIA, origen="seguridad",
                                  texto="Comparada con la primera foto, la lesión muestra cambios que deben evaluarse hoy."))
        signos = comp.signos_loxosceles
        if any(getattr(signos, k) == "presente" for k in _SIGNOS_CLAVE_LOXOSCELES):
            motivos.append(Motivo(urgencia=U.URGENCIA, origen="seguridad",
                                  texto="La foto actual muestra signos que podrían ser compatibles con araña de rincón."))
        if comp.calidad_comparable == "no" or comp.confianza == "baja":
            concluyente = False
            motivos.append(Motivo(urgencia=U.CONSULTA_24H, origen="seguridad",
                                  texto="Las fotos no permitieron una comparación confiable."))

    nivel = mayor_urgencia(U.CONSULTA_MEDICA, *(m.urgencia for m in motivos))
    motivos.sort(key=lambda m: m.urgencia.rango, reverse=True)
    titulo, accion = TEXTOS[nivel]
    cuidados, no_hacer, fuentes = cuidados_por_contexto(sintomas, None, causas_previas)
    return Resultado(
        urgencia=nivel, titulo=titulo, accion=accion, motivos=motivos,
        analisis_ia_disponible=comp is not None, ia_autorizada=ia_autorizada, concluyente=concluyente,
        hallazgos_visuales=comp.cambios if comp else [],
        signos_loxosceles=comp.signos_loxosceles if comp else None,
        primeros_cuidados=_limpiar(cuidados, 10), no_hacer=_limpiar(no_hacer, 8),
        contactos=list(catalogo.CONTACTOS),
        fuentes=[{"nombre": FUENTES[i][0], "url": FUENTES[i][1]} for i in fuentes],
        seguimiento={
            "como_la_ve": entrada.como_la_ve, "paso_marca": entrada.paso_marca,
            "tamano": TEXTO_TAMANO[comp.tamano] if comp else None,
            "color": TEXTO_COLOR[comp.color] if comp else None,
            "marca": TEXTO_MARCA[comp.supera_marca] if comp else None,
        },
        aviso=AVISO,
    )
