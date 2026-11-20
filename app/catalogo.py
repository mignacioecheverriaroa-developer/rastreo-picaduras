"""Fuente única de verdad: causas consideradas (solo fauna presente en Chile), síntomas,
opciones del formulario y contactos de emergencia. El frontend, el prompt de la IA,
el esquema JSON y las reglas de triage se construyen desde aquí.

Cualquier cambio clínico en este archivo debe ser revisado por un profesional de la salud.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Causa:
    id: str
    nombre: str
    grupo: str  # aracnido | insecto | animal | marino | no_picadura
    nombre_cientifico: str = ""
    nota_clinica: str = ""  # usada en el prompt de la IA
    puede_verse: bool = True  # si tiene sentido ofrecerla en "¿viste al animal?"


CAUSAS: tuple[Causa, ...] = (
    # --- Arácnidos ---
    Causa("arana_rincon", "Araña de rincón", "aracnido", "Loxosceles laeta",
          "Café/pardo, patas largas y finas, mancha en forma de violín en el cefalotórax, 6 ojos. "
          "Lesión: dolor urente inmediato o en pocas horas, eritema y edema que evoluciona a placa "
          "livedoide (zonas pálidas/isquémicas alternadas con zonas violáceas-equimóticas, bordes "
          "irregulares, halo eritematoso), ampolla o vesícula a veces hemorrágica, necrosis y escara "
          "en días. Variante edematosa (frecuente en cara). Forma cutáneo-visceral: orina oscura o "
          "roja, ictericia, fiebre, compromiso general, habitualmente 12 a 24 h tras la mordedura (hasta 48 h). "
          "Necrosis en 3-4 días y escara en 4-7 días. Peor pronóstico en niños y mordeduras en la cabeza. "
          "El tamaño de la lesión NO predice el compromiso sistémico (MINSAL 2016)."),
    Causa("arana_trigo", "Araña del trigo / viuda negra / poto colorado", "aracnido", "Latrodectus spp.",
          "Negra brillante con mancha roja en el abdomen; hábitat rural (trigales, alfalfa, piedras). "
          "Lesión local escasa (1-2 puntos, leve eritema). Dolor que se irradia, calambres y rigidez "
          "muscular (abdomen, pecho, espalda), sudoración, hipertensión, ansiedad."),
    Causa("otra_arana", "Otra araña (tigre, pollito, saltarina u otra)", "aracnido", "",
          "En general reacción local leve: pápula dolorosa o pruriginosa sin placa livedoide."),
    Causa("escorpion", "Escorpión / alacrán", "aracnido", "",
          "Especies chilenas de baja toxicidad: dolor local intenso, poco signo visible."),
    Causa("garrapata", "Garrapata", "aracnido", "",
          "El ácaro suele verse adherido a la piel; luego pápula con punto central."),
    Causa("acaro_sarna", "Ácaro de la sarna", "aracnido", "Sarcoptes scabiei",
          "Pápulas y surcos en pliegues, entre dedos, muñecas, cintura; picazón nocturna; varios convivientes."),
    # --- Insectos ---
    Causa("mosquito", "Mosquito / zancudo", "insecto", "Culex spp. y otros",
          "Pápulas o ronchas pruriginosas, a menudo múltiples, en zonas expuestas."),
    Causa("mosquito_aedes", "Mosquito Aedes aegypti (vector del dengue)", "insecto", "Aedes aegypti",
          "Lesión indistinguible de otro mosquito. Relevante por contexto: Rapa Nui y zonas con "
          "hallazgos (Arica y Parinacota, Tarapacá, Valparaíso, Metropolitana). Importa la fiebre posterior."),
    Causa("pulga", "Pulga", "insecto", "",
          "Pápulas pequeñas agrupadas o en línea, con punto central, típicamente en tobillos y piernas; mascotas."),
    Causa("chinche_cama", "Chinche de cama", "insecto", "Cimex lectularius",
          "Pápulas en línea o grupos de 3 en piel expuesta durante el sueño; aparecen al despertar."),
    Causa("vinchuca", "Vinchuca", "insecto", "Triatoma infestans",
          "Picadura nocturna indolora en zonas expuestas (cara, brazos). Edema palpebral unilateral "
          "(signo de Romaña) sugiere infección. Relevante por enfermedad de Chagas: requiere examen."),
    Causa("abeja", "Abeja", "insecto", "Apis mellifera",
          "Pápula/roncha dolorosa con edema; puede quedar el aguijón. Riesgo de anafilaxia."),
    Causa("avispa", "Avispa (chaqueta amarilla u otra)", "insecto", "Vespula germanica, Polistes spp.",
          "Roncha dolorosa con edema, sin aguijón retenido; puede picar varias veces. Riesgo de anafilaxia."),
    Causa("tabano", "Tábano / colihuacho", "insecto", "",
          "Pápula dolorosa y roncha, a veces con pequeño sangrado puntual; sur de Chile en verano."),
    Causa("hormiga", "Hormiga", "insecto", "", "Pápulas o pústulas pequeñas, ardor local."),
    Causa("piojo", "Piojo", "insecto", "", "Picazón y excoriaciones en cuero cabelludo, nuca o cuerpo."),
    Causa("oruga_urticante", "Cuncuna u oruga urticante", "insecto", "",
          "Dermatitis por contacto: ronchas lineales o en placa con ardor, tras tocar una oruga con pelos."),
    # --- Animales (mordeduras) ---
    Causa("mordedura_perro", "Mordedura de perro", "animal", "",
          "Punciones y/o desgarros con forma de arcada dentaria. Riesgo de infección; evaluar profilaxis."),
    Causa("mordedura_gato", "Mordedura o rasguño de gato", "animal", "",
          "Punciones profundas pequeñas o rasguños lineales; alto riesgo de infección."),
    Causa("mordedura_murcielago", "Mordedura, rasguño o contacto con murciélago", "animal", "",
          "Marcas mínimas que pueden no verse. En Chile el murciélago es el principal reservorio de "
          "rabia: SIEMPRE requiere evaluación médica urgente, aunque no se vea lesión."),
    Causa("mordedura_roedor", "Mordedura de roedor (ratón, rata)", "animal", "",
          "Punciones pequeñas pareadas; riesgo infeccioso."),
    Causa("mordedura_culebra", "Mordedura de culebra (cola larga o cola corta)", "animal",
          "Philodryas chamissonis, Galvarinus chilensis",
          "Una o dos punciones con dolor, eritema, edema progresivo y equimosis; en casos graves "
          "compromete gran parte de la extremidad."),
    Causa("mordedura_otro_animal", "Mordedura de otro animal (zorro, hurón/quique, caballo, etc.)", "animal", "",
          "Lesión según el animal. Mamífero silvestre: evaluar riesgo de rabia."),
    # --- Marinos ---
    Causa("fragata_portuguesa", "Fragata portuguesa / medusa", "marino", "Physalia physalis",
          "Lesiones lineales en latigazo, eritematosas y muy dolorosas tras contacto en playa o mar."),
    # --- Diferenciales que no son picaduras ---
    Causa("moreton", "Moretón (golpe)", "no_picadura", "",
          "Equimosis sin punto central ni ampolla; color que evoluciona de rojo-violáceo a verde-amarillo; "
          "antecedente de golpe.", puede_verse=False),
    Causa("reaccion_alergica", "Reacción alérgica o dermatitis de contacto", "no_picadura", "",
          "Ronchas (habones) cambiantes o placas con picazón, a veces lejos del sitio inicial.", puede_verse=False),
    Causa("infeccion_cutanea", "Infección de la piel (celulitis o absceso)", "no_picadura", "",
          "Eritema difuso que se extiende, calor, dolor, pus o fluctuación, línea roja ascendente, fiebre. "
          "Frecuentemente confundida con 'picadura de araña'.", puede_verse=False),
    Causa("herida_trauma", "Herida, rasguño o quemadura", "no_picadura", "", "", puede_verse=False),
    Causa("no_determinada", "No se puede determinar", "no_picadura", "", "", puede_verse=False),
)

CAUSAS_POR_ID = {c.id: c for c in CAUSAS}
IDS_CAUSAS = tuple(CAUSAS_POR_ID)

# Opciones para "¿viste al animal?"
ANIMAL_VISTO = {"no_vio": "No lo vi", "no_seguro": "Vi algo pero no estoy seguro/a"} | {
    c.id: c.nombre for c in CAUSAS if c.puede_verse
}

SINTOMAS: dict[str, str] = {
    # Sistémicos / alarma
    "dificultad_respirar": "Dificultad para respirar, silbido o ahogo",
    "hinchazon_cara": "Hinchazón de labios, lengua, garganta o párpados",
    "desmayo_confusion": "Desmayo, mareo intenso o confusión",
    "orina_oscura": "Orina oscura, roja o color café",
    "piel_amarilla": "Piel u ojos amarillos",
    "calambres_rigidez": "Calambres o rigidez muscular que se extiende (abdomen, pecho, espalda)",
    "sudoracion_palpitaciones": "Sudoración intensa o palpitaciones",
    "vomitos": "Náuseas o vómitos",
    "fiebre": "Fiebre o escalofríos",
    "ronchas_lejos": "Ronchas o picazón en zonas lejos de la lesión",
    "sangrado": "Sangrado de encías o nariz, o moretones sin golpe",
    # Locales
    "mancha_violacea": "La mancha se pone violácea, azulada, gris o negra",
    "halo_palido": "Zona pálida o blanca alrededor o dentro de la lesión",
    "ampolla": "Ampolla (con líquido claro o con sangre)",
    "lesion_crece": "La zona roja o hinchada está creciendo",
    "ardor_quemazon": "Dolor tipo ardor o quemazón",
    "calor_pus": "Calor, pus o una línea roja que sube desde la lesión",
    "picazon_local": "Picazón solo en la zona",
    "varios_puntos": "Varios puntos en línea o agrupados",
    "herida_abierta": "Marcas de dientes o herida abierta",
    "golpe_previo": "Hubo un golpe o caída antes de que apareciera",
}

TIEMPO_DESDE = {
    "menos_1h": "Menos de 1 hora", "1_6h": "Entre 1 y 6 horas", "6_24h": "Entre 6 y 24 horas",
    "1_3d": "Entre 1 y 3 días", "mas_3d": "Más de 3 días", "no_se": "No sé",
}
ZONAS = {
    "cabeza_cara": "Cabeza o cara", "cuello": "Cuello", "tronco": "Pecho, abdomen o espalda",
    "brazo_mano": "Brazo o mano", "pierna_pie": "Pierna o pie", "boca_garganta": "Dentro de la boca o garganta",
    "otra": "Otra zona",
}
DOLOR = {"ninguno": "Sin dolor", "leve": "Leve", "moderado": "Moderado", "intenso": "Intenso"}
CANTIDAD = {"una": "Una lesión", "varias": "Entre 2 y 9", "muchas": "10 o más"}
EDAD = {"menor_5": "Menor de 5 años", "5_17": "Entre 5 y 17 años", "18_64": "Entre 18 y 64 años",
        "65_mas": "65 años o más"}
REGIONES = {
    "arica": "Arica y Parinacota", "tarapaca": "Tarapacá", "antofagasta": "Antofagasta",
    "atacama": "Atacama", "coquimbo": "Coquimbo", "valparaiso": "Valparaíso (continental)",
    "rapa_nui": "Rapa Nui (Isla de Pascua)", "metropolitana": "Metropolitana", "ohiggins": "O'Higgins",
    "maule": "Maule", "nuble": "Ñuble", "biobio": "Biobío", "araucania": "La Araucanía",
    "los_rios": "Los Ríos", "los_lagos": "Los Lagos", "aysen": "Aysén", "magallanes": "Magallanes",
    "fuera_chile": "Fuera de Chile",
}
REGIONES_CON_AEDES = {"arica", "tarapaca", "rapa_nui", "valparaiso", "metropolitana"}

CONTACTOS = (
    {"nombre": "SAMU (ambulancia)", "telefono": "131", "detalle": "Emergencias con riesgo vital, 24/7."},
    {"nombre": "Salud Responde (MINSAL)", "telefono": "6003607777",
     "detalle": "Orientación de profesionales de salud, 24/7: 600 360 7777."},
    {"nombre": "CITUC – Emergencias toxicológicas", "telefono": "+56226353800",
     "detalle": "Centro de Información Toxicológica UC, 24/7: 22 635 3800."},
)
