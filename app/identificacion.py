"""Arma el resultado de "Identificar un animal" a partir de la salida de la IA.

Igual que en el triage, las reglas de seguridad son deterministas y no dependen de la redacción de la IA:
si la araña de rincón no está descartada, el aviso aparece siempre, aunque la especie más probable sea otra.
"""
from app.especies import ESPECIES_POR_ID, ORDEN_PELIGRO, ficha
from app.schemas import CandidatoEspecie, IdentificacionIA, ResultadoIdentificacion

AVISO = ("Identificación orientativa hecha con una sola foto: puede equivocarse y no reemplaza a un experto. "
         "Ante la duda, trata a cualquier araña café de patas largas como si fuera una araña de rincón.")

ORDEN_PROB = {"alta": 3, "media": 2, "baja": 1}
ARANAS = {"arana_rincon", "arana_trigo", "arana_tigre", "arana_pollito", "otra_arana"}

ALERTAS = {
    "arana_rincon": ("peligro", "No se puede descartar una araña de rincón",
                     "No la toques ni la aplastes con la mano. Si mordió a alguien, vayan hoy a un servicio de "
                     "urgencia, aunque la lesión parezca pequeña."),
    "arana_trigo": ("peligro", "Podría ser una araña del trigo",
                    "No la toques. Si mordió a alguien, vayan a urgencia de inmediato; si aparecen calambres que se "
                    "extienden o dificultad para respirar, llamen al 131."),
    "vinchuca": ("peligro", "Podría ser una vinchuca",
                 "No la toques ni la aplastes con la mano. Avisa a la SEREMI de Salud de tu región. Si picó a "
                 "alguien, consulten: el Chagas se detecta con un examen de sangre."),
    "mosquito_aedes": ("aviso", "Podría ser el mosquito del dengue",
                       "Avisa a la SEREMI de Salud de tu región para que lo revisen. Si alguien tiene fiebre en "
                       "los días siguientes a una picadura, que consulte."),
}


def _ordenar(candidatos: list[CandidatoEspecie]) -> list[CandidatoEspecie]:
    """Mayor probabilidad primero; a igual probabilidad, la más peligrosa primero (precaución)."""
    vistos, unicos = set(), []
    for c in candidatos:
        if c.especie not in vistos:
            vistos.add(c.especie)
            unicos.append(c)
    return sorted(unicos, key=lambda c: (-ORDEN_PROB[c.probabilidad],
                                         -ORDEN_PELIGRO[ESPECIES_POR_ID[c.especie].peligro]))


def _resumen(c: CandidatoEspecie) -> dict:
    e = ESPECIES_POR_ID[c.especie]
    return {"id": e.id, "nombre": e.nombre, "probabilidad": c.probabilidad, "peligro": e.peligro,
            "dibujo": e.dibujo, "fundamento": c.fundamento}


def requiere_plan() -> ResultadoIdentificacion:
    return ResultadoIdentificacion(
        estado="requiere_suscripcion", titulo="La identificación con foto es parte del Plan con IA",
        mensaje="Puedes buscar el animal en las fichas sin costo. Si no estás seguro de qué es, no lo toques.",
        aviso=AVISO)


def construir(ia: IdentificacionIA | None) -> ResultadoIdentificacion:
    if ia is None:
        return ResultadoIdentificacion(
            estado="sin_ia", titulo="No pude analizar la foto ahora",
            mensaje="Puedes buscar el animal en las fichas. Si no estás seguro de qué es, no lo toques.",
            aviso=AVISO)

    if ia.tipo_imagen == "lesion_piel":
        return ResultadoIdentificacion(
            estado="es_lesion", titulo="Parece una foto de la piel",
            mensaje="Para revisar una picadura o lesión, usa «Revisar una picadura»: ahí te digo con qué urgencia "
                    "consultar.", consejo_foto=ia.consejo_foto, aviso=AVISO)
    if ia.tipo_imagen in {"otro", "no_valida"}:
        return ResultadoIdentificacion(
            estado="no_valida", titulo="No veo una araña ni un insecto",
            mensaje="Prueba con otra foto donde el animal se vea completo y enfocado, sin acercar la mano.",
            consejo_foto=ia.consejo_foto, aviso=AVISO)

    candidatos = _ordenar([c for c in ia.candidatos])
    hay_arana = any(c.especie in ARANAS for c in candidatos)
    rincon_abierta = ia.rincon_descartada == "no" or any(c.especie == "arana_rincon" for c in candidatos)
    # Piso de seguridad: si la IA no descartó la araña de rincón, debe figurar como posibilidad
    if rincon_abierta and not any(c.especie == "arana_rincon" for c in candidatos):
        candidatos.append(CandidatoEspecie(especie="arana_rincon", probabilidad="baja",
                                           fundamento="No se pudo descartar con esta foto."))

    alertas = []
    for especie in ("arana_rincon", "arana_trigo", "vinchuca", "mosquito_aedes"):
        if any(c.especie == especie for c in candidatos):
            nivel, titulo, texto = ALERTAS[especie]
            alertas.append({"especie": especie, "nivel": nivel, "titulo": titulo, "texto": texto})

    validos = [c for c in candidatos if c.especie != "no_identificable"]
    no_concluyente = (ia.calidad_imagen == "insuficiente" or not validos
                      or candidatos[0].especie == "no_identificable")

    if no_concluyente:
        mensaje = ("No pude reconocerlo con seguridad." +
                   (" Como no puedo descartar una araña peligrosa, trátala como si lo fuera." if rincon_abierta
                    or hay_arana else ""))
        return ResultadoIdentificacion(
            estado="no_concluyente", titulo="No pude identificarlo con seguridad", mensaje=mensaje,
            principal=ficha(ESPECIES_POR_ID["no_identificable"]), otras=[_resumen(c) for c in validos],
            alertas=alertas, rasgos_observados=ia.rasgos_observados[:6], confianza="baja",
            consejo_foto=ia.consejo_foto or "Toma la foto más cerca y con buena luz, sin acercar la mano.",
            aviso=AVISO)

    principal = validos[0]
    e = ESPECIES_POR_ID[principal.especie]
    titulo = {"alta": f"Se parece mucho a: {e.nombre}", "media": f"Podría ser: {e.nombre}",
              "baja": f"No es seguro, pero podría ser: {e.nombre}"}[principal.probabilidad]
    confianza = "media" if ia.calidad_imagen == "limitada" and ia.confianza == "alta" else ia.confianza
    otras = validos[1:3]
    otras += [c for c in validos[3:] if c.especie in ALERTAS]  # las peligrosas nunca quedan fuera
    return ResultadoIdentificacion(
        estado="identificado", titulo=titulo, mensaje=principal.fundamento,
        principal=ficha(e), otras=[_resumen(c) for c in otras], alertas=alertas,
        rasgos_observados=ia.rasgos_observados[:6], probabilidad=principal.probabilidad, confianza=confianza,
        consejo_foto=ia.consejo_foto, aviso=AVISO)
