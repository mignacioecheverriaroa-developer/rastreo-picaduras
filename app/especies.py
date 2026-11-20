"""Fichas de especies para "Identificar un animal": arañas, insectos y otros artrópodos presentes en Chile.

Fuente única de verdad para el prompt de identificación, el esquema JSON y las fichas que muestra la app.
Cada ficha cita sus fuentes (ver FUENTES_ESPECIES y docs/fuentes_clinicas.md). Regla de seguridad: ninguna
ficha pide tomar, tocar ni acercarse al animal; el consejo es mantener distancia y fotografiar.
"""
from dataclasses import dataclass

FUENTES_ESPECIES: dict[str, tuple[str, str]] = {
    "F1": ("MINSAL, Guía para el Manejo de Mordedura de Araña de los Rincones (2016)",
           "https://postgrados.umayor.cl/wp-content/uploads/2020/02/Guía-para-el-Manejo-de-Mordedura-de-Araña-de-los-Rincones-Loxosceles-laeta.pdf"),
    "F2": ("MINSAL, recomendaciones para prevenir la mordedura de araña de rincón (campaña de verano)",
           "https://www.meganoticias.cl/nacional/510193-prevencion-mordedura-arana-rincon-verano-salud-minsal-24-12-2025.html"),
    "F3": ("IST, Prevención de mordeduras y tratamiento a seguir",
           "https://ist.cl/wp-content/uploads/2023/08/Prevencion-de-Mordeduras.pdf"),
    "F5": ("Servicio Andaluz de Salud, protocolo de picaduras",
           "https://www.sspa.juntadeandalucia.es/servicioandaluzdesalud/sites/default/files/sincfiles/wsas-media-mediafile_sasdocumento/2020/PICADURAS.pdf"),
    "F7": ("ARS Medica, Latrodectismo: caso clínico y revisión (2017)",
           "https://arsmedica.cl/index.php/MED/article/view/1003"),
    "F11": ("MINSAL, Enfermedad de Chagas: información a la comunidad",
            "https://diprece.minsal.cl/programas-de-salud/programas-enfermedades-transmisibles/chagas/informacion-a-la-comunidad-chagas/"),
    "F12": ("MINSAL, eliminar criaderos del mosquito Aedes aegypti", "https://www.minsal.cl/?p=141178"),
    "F13": ("MINSAL, ISP confirma Aedes aegypti en la Región Metropolitana (2026)", "https://www.minsal.cl/?p=141031"),
    "F14": ("SAG, ficha de la avispa chaqueta amarilla (Vespula germanica)",
            "https://www.sag.gob.cl/sites/default/files/vespula_germanica.pdf"),
    "F16": ("Meganoticias (2026), araña de rincón y araña tigre: qué hacer y cómo prevenir",
            "https://www.meganoticias.cl/nacional/534987-tras-caso-en-coquimbo-que-hacer-ante-una-picadura-arana-de-rincon-28-10-2026.html"),
    "F15": ("Boletín Chileno de Parasitología (1998), brotes de picaduras de escorpión en Chile",
            "https://search.bvsalud.org/gim/resource/es/lil-233097"),
}

PELIGRO = {
    "alto": "Peligrosa",
    "medio": "Precaución",
    "bajo": "Poco peligrosa",
    "desconocido": "Sin identificar",
}

NO_TOCAR = "No la tomes ni la toques con las manos. Mantén distancia y, si quieres, sácale una foto."


@dataclass(frozen=True)
class Especie:
    id: str
    nombre: str
    grupo: str  # arana | escorpion | insecto | acaro | otro
    peligro: str  # alto | medio | bajo | desconocido
    resumen: str
    como_reconocerla: tuple[str, ...]
    donde_vive: str
    si_la_encuentras: tuple[str, ...]
    si_te_pica: str
    prevencion: tuple[str, ...]
    rasgos_para_ia: str  # solo para el prompt
    dibujo: str  # clave en AVATARES.BICHOS
    nombre_cientifico: str = ""
    causa: str | None = None  # id en catalogo.CAUSAS para "Revisar una picadura"
    fuentes: tuple[str, ...] = ()


ESPECIES: tuple[Especie, ...] = (
    Especie(
        "arana_rincon", "Araña de rincón", "arana", "alto",
        "La araña más peligrosa de Chile. No es agresiva: muerde cuando queda apretada contra la piel, "
        "por ejemplo al vestirse o en la cama. Su mordedura necesita atención médica.",
        ("Color café o pardo, sin dibujos llamativos en las patas.",
         "Patas largas y finas en relación con el cuerpo.",
         "Una mancha más oscura con forma de violín en la parte delantera del cuerpo.",
         "Seis ojos (la mayoría de las arañas tiene ocho); cuesta verlos sin acercarse.",
         "Se mueve rápido y huye de la luz."),
        "Dentro de las casas: rincones, detrás de cuadros y muebles, en closets, entre ropa guardada y en "
        "lugares que se limpian poco. Más activa de noche y en los meses de calor.",
        (NO_TOCAR,
         "No la aplastes con la mano ni descalzo.",
         "Si mordió a alguien, lleven una foto (o la araña, solo si ya está muerta o atrapada sin riesgo) al "
         "servicio de urgencia para identificarla."),
        "Ve a un servicio de urgencia el mismo día, aunque la lesión parezca pequeña. El tamaño de la lesión no "
        "indica la gravedad. Usa «Revisar una picadura» para saber qué hacer mientras llegas.",
        ("Separa las camas unos 10 cm de la pared y evita que la ropa de cama toque el suelo.",
         "No cuelgues ropa ni toallas en las paredes; sacude la ropa y los zapatos antes de usarlos.",
         "Limpia y aspira detrás de muebles y cuadros, y en rincones y closets.",
         "No mates a la araña tigre: es su depredadora natural."),
        "Loxosceles laeta: cuerpo café/pardo uniforme, 8-15 mm de cuerpo, patas largas, finas y sin bandas; "
        "mancha oscura en forma de violín en el cefalotórax (cuello del violín hacia el abdomen); 6 ojos en "
        "3 pares; abdomen oval café sin manchas; postura aplanada pegada a la superficie.",
        "arana", "Loxosceles laeta", "arana_rincon", ("F1", "F2", "F16")),
    Especie(
        "arana_trigo", "Araña del trigo / poto colorado", "arana", "alto",
        "Araña de zonas rurales cuyo veneno afecta los músculos y el sistema nervioso. Su mordedura necesita "
        "atención médica urgente.",
        ("Negra y brillante, con el abdomen redondo como una bolita.",
         "Mancha roja o anaranjada en el abdomen (a veces en forma de reloj de arena).",
         "Patas negras y relativamente cortas comparadas con la araña de rincón."),
        "Campos, trigales y alfalfa, bajo piedras, maderas o fardos. Es poco común dentro de las casas.",
        (NO_TOCAR,
         "Usa guantes gruesos al trabajar en el campo, mover piedras o manipular fardos."),
        "Ve a urgencia de inmediato. Si aparecen calambres que se extienden, sudoración intensa o dificultad "
        "para respirar, llama al 131.",
        ("Usa guantes y ropa de manga larga en labores agrícolas.",
         "Revisa y sacude la ropa y el calzado que quedaron en el campo."),
        "Latrodectus spp.: araña negra brillante, abdomen globoso grande con mancha roja/anaranjada "
        "(dorsal o ventral, a veces en reloj de arena); patas negras; cefalotórax pequeño.",
        "arana_trigo", "Latrodectus spp.", "arana_trigo", ("F7", "F3")),
    Especie(
        "arana_tigre", "Araña tigre", "arana", "bajo",
        "Es inofensiva para las personas y ayuda en casa: caza a la araña de rincón. Por eso no conviene matarla.",
        ("Cuerpo pequeño, gris o crema, con manchitas.",
         "Patas muy largas y delgadas, con bandas claras y oscuras (de ahí su nombre).",
         "Se mueve lento."),
        "Dentro de las casas, en muros y techos, a menudo en los mismos lugares que la araña de rincón.",
        ("Déjala tranquila: es una aliada natural contra la araña de rincón.",
         "Si te molesta, sácala de la pieza con un frasco y una hoja, sin tocarla."),
        "Su picadura en personas es muy poco frecuente. Si notas una lesión, revísala con «Revisar una picadura».",
        ("Su presencia indica que puede haber arañas de rincón cerca: revisa rincones, cuadros y closets.",),
        "Scytodes globula: cuerpo pequeño y redondeado, gris claro o crema con manchas oscuras; patas "
        "extremadamente largas y finas con anillos claros y oscuros; movimientos lentos.",
        "arana_tigre", "Scytodes globula", "otra_arana", ("F16",)),
    Especie(
        "arana_pollito", "Araña pollito (tarántula chilena)", "arana", "bajo",
        "Tarántula grande y peluda, tranquila y poco peligrosa para las personas. Sus pelos pueden irritar la "
        "piel y los ojos.",
        ("Grande (el cuerpo puede medir varios centímetros) y cubierta de pelos.",
         "Color café, rojizo o grisáceo; patas gruesas.",
         "Camina lento por el suelo."),
        "Campo y cerros de la zona central y norte, en cuevas en la tierra. A veces entra a patios.",
        (NO_TOCAR,
         "No la tengas como mascota sin informarte: sus pelos causan picazón y es fauna nativa."),
        "Su mordedura duele pero rara vez es seria. Si te pica o tocaste sus pelos y te pican los ojos o la piel, "
        "usa «Revisar una picadura».",
        ("Revisa el calzado si lo dejas fuera de la casa en zonas rurales.",),
        "Terafósido chileno (p. ej. Grammostola spp., Euathlus spp.): araña grande, robusta, muy pilosa, "
        "patas gruesas, color café, rojizo o grisáceo.",
        "pollito", "Grammostola spp. y otras", "otra_arana", ()),
    Especie(
        "otra_arana", "Otra araña (de jardín, saltarina u otra)", "arana", "bajo",
        "La mayoría de las arañas de Chile son inofensivas para las personas y controlan insectos.",
        ("No coincide con la araña de rincón, del trigo, tigre ni pollito.",),
        "Jardines, ventanas, rincones y plantas.",
        ("Si no estás seguro de que no sea una araña de rincón, trátala como si lo fuera: no la toques.",
         "Para sacarla, usa un frasco y una hoja sin tocarla."),
        "Suelen causar una reacción leve. Si te pica, revisa la lesión con «Revisar una picadura».",
        ("Mantén ventanas con malla y ordena los rincones.",),
        "Cualquier otra araña presente en Chile (de tela orbicular, saltarina, de jardín, cazadora, etc.).",
        "arana_jardin", "", "otra_arana", ()),
    Especie(
        "escorpion", "Escorpión o alacrán", "escorpion", "medio",
        "Los escorpiones de Chile tienen veneno de baja toxicidad: la picadura duele mucho, pero rara vez es "
        "grave. Sus picaduras son poco frecuentes.",
        ("Pinzas delanteras y una cola segmentada que termina en un aguijón curvo.",
         "Color amarillento, café o negruzco según la especie."),
        "Zonas secas, bajo piedras y troncos; a veces entra a viviendas nuevas o cercanas a cerros, sobre todo en verano.",
        (NO_TOCAR,
         "Sacude ropa, toallas y zapatos antes de usarlos en zonas donde se han visto."),
        "Lava la zona y consulta dentro de 24 horas, o antes si el dolor es muy intenso, si es un niño o si "
        "aparecen otros síntomas. Usa «Revisar una picadura».",
        ("Sella grietas y espacios bajo las puertas.", "No camines descalzo de noche en patios."),
        "Escorpiones chilenos (Bothriurus, Brachistosternus, Caraboctonus): pedipalpos con pinzas, metasoma "
        "segmentado con telson y aguijón; color amarillento a café oscuro.",
        "escorpion", "Bothriurus, Brachistosternus y otros", "escorpion", ("F15",)),
    Especie(
        "vinchuca", "Vinchuca", "insecto", "alto",
        "Insecto que puede transmitir la enfermedad de Chagas. El riesgo no es la picadura en sí, sino sus "
        "deposiciones en la piel. Si la encuentras en tu casa, avisa a la autoridad sanitaria.",
        ("Cuerpo alargado y aplanado, café oscuro o negro.",
         "Bordes del abdomen con franjas amarillas o anaranjadas.",
         "Cabeza alargada con antenas y una trompa recta.",
         "Del tamaño de una moneda grande o un poco más (unos 2-3 cm)."),
        "Zona endémica de Chile: desde Arica y Parinacota hasta O'Higgins, incluida la Región Metropolitana. "
        "Vive en grietas de casas de adobe o barro, techos de paja, gallineros, corrales y leñeras. Sale de noche.",
        (NO_TOCAR,
         "No la aplastes con la mano: sus deposiciones pueden transmitir el parásito.",
         "Avisa a la SEREMI de Salud de tu región para que revise la vivienda."),
        "No te rasques ni te frotes los ojos. Lava la zona y consulta: el Chagas se detecta con un examen de "
        "sangre. Usa «Revisar una picadura».",
        ("Repara grietas en muros y techos.", "Mantén gallineros, corrales y leña lejos de la casa.",
         "Usa mosquiteros en zonas rurales de la zona endémica."),
        "Triatoma infestans: chinche hematófaga de 2-3 cm, cuerpo alargado y aplanado café oscuro/negro, "
        "conexivo (borde del abdomen) con bandas amarillas o anaranjadas alternadas, cabeza cónica alargada "
        "con antenas y probóscide recta.",
        "vinchuca", "Triatoma infestans", "vinchuca", ("F11",)),
    Especie(
        "abeja", "Abeja", "insecto", "medio",
        "Pica solo para defenderse y deja el aguijón en la piel. En personas alérgicas, una sola picadura "
        "puede causar una reacción grave.",
        ("Cuerpo café dorado y peludo, con bandas más oscuras.",
         "Cintura poco marcada; vuela entre flores."),
        "Jardines, campos y flores; colmenas en árboles, techos o entretechos.",
        ("No la golpees: aléjate con calma.", "No te acerques a colmenas ni enjambres."),
        "Si quedó el aguijón, retíralo raspando con el borde de una tarjeta, sin apretarlo. Si aparece "
        "dificultad para respirar o hinchazón de cara o labios, llama al 131.",
        ("Usa calzado al caminar por pasto con flores.",
         "Si eres alérgico, conversa con tu médico sobre cómo protegerte."),
        "Apis mellifera: pilosa, café dorada con bandas oscuras en el abdomen, cintura poco marcada, patas "
        "traseras con canasta de polen.",
        "abeja", "Apis mellifera", "abeja", ("F5",)),
    Especie(
        "avispa_chaqueta_amarilla", "Avispa chaqueta amarilla", "insecto", "medio",
        "Avispa introducida que se acerca a la comida y puede picar varias veces. En personas alérgicas, "
        "la picadura puede ser grave.",
        ("Cuerpo negro con manchas y bandas amarillas, sin pelos.",
         "Antenas negras, patas cortas y abdomen abultado con poca cintura.",
         "Se acerca a la carne, el pescado, la fruta y las bebidas dulces."),
        "Zona centro y sur de Chile, sobre todo a fines de verano. Hace nidos bajo tierra o en huecos.",
        ("No la golpees ni manotees: aléjate con calma.",
         "No manipules nidos activos; si hay uno cerca de tu casa, pide ayuda especializada.",
         "Mira dentro de vasos y latas antes de beber al aire libre."),
        "Lava la zona y aplica frío. Si aparece dificultad para respirar o hinchazón de cara o labios, llama "
        "al 131. Si hubo muchas picaduras, ve a urgencia.",
        ("Tapa la comida y la basura al aire libre.",
         "En primavera, el SAG recomienda trampas de botella para capturar reinas."),
        "Vespula germanica: avispa negra con manchas y bandas amarillas, sin pelo, antenas negras, patas "
        "cortas, abdomen abultado unido al tórax casi sin cintura visible.",
        "avispa", "Vespula germanica", "avispa", ("F14", "F5")),
    Especie(
        "avispa_papelera", "Avispa papelera", "insecto", "medio",
        "Avispa de cintura fina que hace nidos de papel con forma de paraguas. Pica si se siente amenazada.",
        ("Cuerpo alargado negro y amarillo, con cintura muy marcada.",
         "Patas largas que cuelgan al volar.",
         "Nidos de papel gris con celdas a la vista, bajo aleros o ramas."),
        "Aleros, techos, cercos y arbustos de la zona central.",
        ("No te acerques al nido ni lo golpees.", "Si el nido está en un lugar de paso, pide ayuda especializada."),
        "Lava la zona y aplica frío. Si aparece dificultad para respirar o hinchazón de cara o labios, llama al 131.",
        ("Revisa aleros y techos al inicio de la primavera, cuando los nidos son pequeños.",),
        "Polistes spp.: avispa esbelta negra y amarilla con cintura (pecíolo) marcada, patas largas colgantes "
        "en vuelo; nido de papel abierto con celdas visibles.",
        "avispa", "Polistes spp.", "avispa", ("F14",)),
    Especie(
        "mosquito_aedes", "Mosquito Aedes aegypti (del dengue)", "insecto", "medio",
        "Puede transmitir dengue, zika, chikungunya y fiebre amarilla. Su presencia en Chile se vigila: si crees "
        "haber visto uno, avisa a la SEREMI de Salud.",
        ("Pequeño (menos de 1 cm), de color negro intenso.",
         "Rayas blancas muy marcadas en las patas y manchas blancas en el cuerpo.",
         "Pica también de día."),
        "Rapa Nui y focos detectados en Arica y Parinacota, Tarapacá, Valparaíso y la Región Metropolitana. Se "
        "cría en agua acumulada en recipientes, dentro y cerca de las casas.",
        ("Si puedes, sácale una foto y avisa de inmediato a la SEREMI de Salud de tu región.",
         "Elimina el agua acumulada alrededor de tu casa."),
        "La picadura se ve igual que la de otro zancudo. Lo importante es la fiebre en los días siguientes: "
        "consulta si aparece. Usa «Revisar una picadura».",
        ("Elimina latas, botellas, neumáticos y objetos que acumulen agua.",
         "Tapa los recipientes con agua y cambia el agua de floreros y bebederos cada 2 a 3 días.",
         "Da vuelta baldes y maceteros, y limpia canaletas."),
        "Aedes aegypti: mosquito pequeño negro con bandas blancas en las patas y diseño blanco en forma de lira "
        "en el tórax.",
        "aedes", "Aedes aegypti", "mosquito_aedes", ("F12", "F13")),
    Especie(
        "zancudo", "Zancudo común", "insecto", "bajo",
        "El zancudo de siempre: molesto, pero en Chile continental su picadura suele ser solo una roncha que pica.",
        ("Café o grisáceo, sin rayas blancas marcadas.", "Patas largas y finas; zumba de noche."),
        "Todo Chile, cerca de agua estancada; más activo al atardecer y de noche.",
        ("Usa mosquiteros y mallas en ventanas.",),
        "Lava la zona y evita rascarte. Si la roncha crece mucho o aparece fiebre, usa «Revisar una picadura».",
        ("Elimina el agua acumulada cerca de la casa.",),
        "Culex spp. y otros zancudos: café o grisáceos, sin bandas blancas marcadas, patas largas.",
        "zancudo", "Culex spp.", "mosquito", ()),
    Especie(
        "tabano", "Tábano o colihuacho", "insecto", "bajo",
        "Mosca grande del sur que pica con fuerza en verano. Duele, pero rara vez es seria.",
        ("Mosca grande y robusta, con ojos enormes.",
         "El colihuacho tiene el cuerpo negro con la parte de atrás anaranjada."),
        "Bosques y campos del sur de Chile en verano.",
        ("Usa ropa clara de manga larga en zonas con muchos tábanos.",),
        "Lava la zona y aplica frío. Si la hinchazón es grande o hay signos de alergia, usa «Revisar una picadura».",
        ("Evita la ropa oscura y el sudor acumulado en zonas de tábanos.",),
        "Tabánidos chilenos (p. ej. Scaptia lata, colihuacho): moscas robustas de ojos grandes; el colihuacho "
        "tiene abdomen anaranjado y tórax negro.",
        "mosca", "Scaptia lata y otros", "tabano", ()),
    Especie(
        "garrapata", "Garrapata", "acaro", "medio",
        "Se pega a la piel para alimentarse. Conviene retirarla bien y vigilar la zona.",
        ("Cuerpo ovalado y aplanado café rojizo; se hincha al alimentarse.",
         "Ocho patas cortas; piezas bucales hacia adelante."),
        "Perros, pasto alto y lugares donde duermen mascotas.",
        ("Revisa a tus mascotas y consulta a su veterinario.",),
        "Si está pegada a tu piel, lo mejor es que la retire un profesional de salud; no la quemes, no la "
        "aprietes ni le pongas aceite. Usa «Revisar una picadura».",
        ("Mantén desparasitadas a tus mascotas.", "Revisa la piel y la ropa después de caminar por pasto alto."),
        "Ixodidae (p. ej. Rhipicephalus sanguineus, garrapata café del perro): ácaro ovalado aplanado café "
        "rojizo, 8 patas, capítulo anterior; ingurgitada se ve globosa gris.",
        "garrapata", "Rhipicephalus sanguineus y otras", "garrapata", ()),
    Especie(
        "pulga", "Pulga", "insecto", "bajo",
        "Insecto muy pequeño que salta. Sus picaduras pican mucho, en grupos o en línea, sobre todo en los tobillos.",
        ("Muy pequeña (2-3 mm), café oscura, aplanada de lado.", "Salta muy alto."),
        "Mascotas, alfombras y camas de animales.",
        ("Trata a tus mascotas con su veterinario y aspira alfombras y camas.",),
        "Lava la zona y evita rascarte. Si se infecta o aparecen muchas ronchas, usa «Revisar una picadura».",
        ("Lava las camas de las mascotas con agua caliente.",),
        "Siphonaptera: insecto diminuto de 2-3 mm, café oscuro, comprimido lateralmente, patas traseras saltadoras.",
        "chinche", "", "pulga", ()),
    Especie(
        "chinche_cama", "Chinche de cama", "insecto", "bajo",
        "Pica de noche mientras duermes. No transmite enfermedades conocidas, pero sus picaduras molestan mucho.",
        ("Ovalada y plana, café rojiza, del tamaño de una semilla de manzana.",
         "Puntitos negros en costuras del colchón y la ropa de cama."),
        "Colchones, somieres, muebles y equipaje.",
        ("Revisa costuras del colchón y del somier.", "Lava la ropa de cama con agua caliente."),
        "Lava la zona y evita rascarte. Usa «Revisar una picadura» si las ronchas son muchas o se infectan.",
        ("Revisa el equipaje al volver de viaje.",),
        "Cimex lectularius: insecto ovalado aplanado café rojizo, 4-7 mm, sin alas.",
        "chinche", "Cimex lectularius", "chinche_cama", ()),
    Especie(
        "hormiga", "Hormiga", "insecto", "bajo",
        "Pueden morder o picar y causar ardor, pero en Chile rara vez es serio.",
        ("Cuerpo en tres partes con cintura muy fina.", "Antenas dobladas; caminan en fila."),
        "Jardines, cocinas y patios.",
        ("Guarda los alimentos cerrados y limpia los restos de comida.",),
        "Lava la zona. Si hay muchas picaduras o signos de alergia, usa «Revisar una picadura».",
        ("Sella las grietas por donde entran a la casa.",),
        "Formicidae: cuerpo en tres segmentos con pecíolo, antenas acodadas.",
        "hormiga", "", "hormiga", ()),
    Especie(
        "cuncuna", "Cuncuna u oruga con pelos", "insecto", "medio",
        "Algunas orugas tienen pelos que causan ardor, ronchas y picazón al tocarlas.",
        ("Larva alargada y segmentada, cubierta de pelos o espinas.",),
        "Árboles, arbustos y jardines, sobre todo en primavera.",
        (NO_TOCAR, "Enséñales a los niños a no tomarlas."),
        "Si la tocaste, no te frotes y lava con agua. Si hay ardor fuerte, ronchas o molestias en los ojos, usa "
        "«Revisar una picadura».",
        ("Usa guantes al podar o trabajar en el jardín.",),
        "Larvas de lepidóptero con pelos o espinas urticantes.",
        "cuncuna", "", "oruga_urticante", ()),
    Especie(
        "no_identificable", "No se pudo identificar", "otro", "desconocido",
        "No pude reconocer el animal con seguridad. Puede que la foto no sea clara o que no sea una de las "
        "especies que conozco.",
        (),
        "",
        (NO_TOCAR,
         "Si no sabes si es una araña de rincón, trátala como si lo fuera."),
        "Si te picó, usa «Revisar una picadura».",
        (),
        "Usa este valor si no reconoces el animal, si no es un artrópodo de Chile o si la imagen no permite decidir.",
        "", "", None, ()),
)

ESPECIES_POR_ID = {e.id: e for e in ESPECIES}
IDS_ESPECIES = tuple(ESPECIES_POR_ID)
# Especies cuya sola posibilidad cambia el mensaje (precaución, aun con probabilidad baja)
PELIGROSAS = {"arana_rincon", "arana_trigo", "vinchuca", "mosquito_aedes"}
ORDEN_PELIGRO = {"alto": 3, "medio": 2, "bajo": 1, "desconocido": 0}


def ficha(e: Especie) -> dict:
    """Ficha pública (sin el texto interno para la IA)."""
    return {
        "id": e.id, "nombre": e.nombre, "nombre_cientifico": e.nombre_cientifico, "grupo": e.grupo,
        "peligro": e.peligro, "etiqueta_peligro": PELIGRO[e.peligro], "resumen": e.resumen,
        "como_reconocerla": list(e.como_reconocerla), "donde_vive": e.donde_vive,
        "si_la_encuentras": list(e.si_la_encuentras), "si_te_pica": e.si_te_pica,
        "prevencion": list(e.prevencion), "dibujo": e.dibujo, "causa": e.causa,
        "fuentes": [{"nombre": FUENTES_ESPECIES[f][0], "url": FUENTES_ESPECIES[f][1]} for f in e.fuentes],
    }
