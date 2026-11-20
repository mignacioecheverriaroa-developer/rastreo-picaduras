# Trazabilidad clínica de Rastreo de Picaduras

Este documento conecta cada regla, cada nivel de urgencia y cada cuidado que entrega la app con una fuente
pública verificable. Sirve para auditar el contenido, para mostrarlo a cualquier profesional de la salud que
quiera revisarlo y para mantenerlo al día.

**Estado de validación:** el contenido fue construido **solo a partir de fuentes oficiales y publicaciones
médicas chilenas**. No ha sido revisado formalmente por un profesional de la salud. Cualquier cambio en
`app/catalogo.py`, `app/triage.py` o `app/prompts.py` debe actualizar este documento.

**Principio de diseño:** ante la duda, la app sube la urgencia; nunca la baja. La IA puede elevar la
urgencia, pero nunca reducir la que fijan las reglas.

## Fuentes

| ID | Fuente | Tipo |
|---|---|---|
| F1 | MINSAL. *Guía para el Manejo de Mordedura de Araña de los Rincones – Loxosceles laeta*, 2016 ([PDF](https://postgrados.umayor.cl/wp-content/uploads/2020/02/Guía-para-el-Manejo-de-Mordedura-de-Araña-de-los-Rincones-Loxosceles-laeta.pdf); también en el [repositorio UC](https://repositorio-az.uc.cl/dspace/items/61d826d0-69bf-44b5-ba6b-91d8ab1657db)) | Oficial |
| F2 | MINSAL, campaña de verano 2025 sobre araña de rincón, citada en [Meganoticias](https://www.meganoticias.cl/nacional/510193-prevencion-mordedura-arana-rincon-verano-salud-minsal-24-12-2025.html) | Oficial (vía prensa) |
| F3 | IST. [*Prevención de mordeduras*](https://ist.cl/wp-content/uploads/2023/08/Prevencion-de-Mordeduras.pdf) | Mutual de seguridad chilena |
| F4 | Toxicólogo F. Torres (UNAB) sobre culebras chilenas, en [G5 Noticias](https://g5noticias.cl/2026/10/24/culebras-chilenas-que-especies-pueden-inocular-veneno-y-que-hacer-si-una-te-muerde/) y [Radio Agricultura](https://www.radioagricultura.cl/noticias/dato-practico/mordedura-de-culebra-en-chile-experto-explica-los-riesgos-y-que-hacer-ante-un-ataque_20261022/), 2026 | Académica (vía prensa) |
| F5 | Servicio Andaluz de Salud. [*Protocolo de picaduras*](https://www.sspa.juntadeandalucia.es/servicioandaluzdesalud/sites/default/files/sincfiles/wsas-media-mediafile_sasdocumento/2020/PICADURAS.pdf), 2020 | Servicio público de salud (España) |
| F6 | Revista Médica de Chile. [Loxoscelismo: serie de casos](https://www.revistamedicadechile.cl/index.php/rmedica/article/view/8892/34022) | Publicación médica chilena |
| F7 | ARS Medica. [*Latrodectismo. Caso clínico y revisión*](https://arsmedica.cl/index.php/MED/article/view/1003), 2017 | Publicación médica chilena |
| F8 | Diario Oficial, 24-07-2026: [alerta sanitaria por Aedes aegypti](https://www.diariooficial.interior.gob.cl/publicaciones/2026/07/24/44507/01/2838436.pdf) | Oficial |
| F9 | MINSAL. [Rabia en murciélagos](https://www.minsal.cl/dia-mundial-de-la-rabia-autoridades-alertan-su-presencia-en-murcielagos-y-refuerzan-vacunacion-en-animales-de-compania/) y [preguntas frecuentes](https://www.minsal.cl/?p=89797) | Oficial |
| F10 | Contactos: [Salud Responde](https://www.ventanillaunicasocial.gob.cl/ficha/311/fono-salud-responde) (600 360 7777, 24/7), SAMU 131 y CITUC 22 635 3800 ([CITUC](https://cituc.uc.cl/wp-content/uploads/2022/09/gas_licuado.pdf)) | Oficial |

## Reglas de urgencia (`app/triage.py → evaluar_sintomas`)

| Regla | Nivel | Fuente y fundamento |
|---|---|---|
| Dificultad para respirar, hinchazón de cara, labios o lengua, desmayo | Emergencia | Signos de anafilaxia; criterio general de urgencia vital (SAMU 131, F10) |
| Orina oscura o roja, piel amarilla | Emergencia | F1, p. 9-10: hemoglobinuria, hematuria e ictericia son signos del loxoscelismo cutáneo-visceral |
| Calambres que se extienden con sudoración, o araña del trigo vista | Emergencia | F7: dolor irradiado, calambres y diaforesis en el latrodectismo |
| Lesión en boca o garganta | Emergencia | Riesgo de obstrucción de la vía aérea por edema |
| Muchas picaduras de abeja o avispa | Emergencia | F5: riesgo de envenenamiento por picaduras múltiples |
| Araña de rincón o del trigo vista | Urgencia (hoy) | F1, p. 10: "no subvalorar la mordedura"; los casos letales se debieron a falta de sospecha o manejo tardío |
| Araña de rincón en menor de 5 años o en la cabeza | Urgencia, con motivo explícito | F1, p. 9: peor pronóstico en niños y en mordeduras en la cabeza |
| Contacto con murciélago | Urgencia | F9: el murciélago es el reservorio de la rabia en Chile; la mordedura puede pasar desapercibida |
| Mordedura de perro, gato, roedor u otro mamífero | Urgencia | F3: lavado y evaluación médica de la herida y de la vacunación antirrábica |
| Mordedura de culebra | Urgencia | F4: el edema puede progresar y comprometer la extremidad |
| Mancha violácea o zona pálida | Urgencia | F1, p. 8: halo azul grisáceo y placa livedoide |
| Ampolla con ardor | Urgencia | F1, p. 8: dolor urente y vesícula en el loxoscelismo cutáneo |
| Vómitos, sangrado o ronchas en otras partes | Urgencia | F1, p. 9: náuseas y vómitos en la forma visceral; signos de compromiso general |
| Fiebre con lesión que crece o con pus | Urgencia | Infección que progresa |
| Fiebre en zona con Aedes aegypti | Urgencia | F8: Aedes en Arica y Parinacota, Tarapacá, Valparaíso, Metropolitana y brote de dengue en Rapa Nui |
| Dolor intenso que aumenta | Urgencia | F1, p. 8: dolor progresivo en el loxoscelismo |
| Vinchuca, garrapata, escorpión o fragata portuguesa | Consulta en 24 h | Evaluación oportuna (Chagas, retiro correcto, dolor) |
| Menor de 5 años, 65 o más, o embarazo | Consulta en 24 h como mínimo | Grupos de mayor riesgo; F1, p. 9 sobre niños |
| Sin signos de alarma | Consulta médica | La app siempre deriva a un profesional |

## Pisos de seguridad sobre la imagen (`motivos_de_imagen`)

| Regla | Nivel | Fundamento |
|---|---|---|
| Cualquiera de: placa livedoide, halo pálido, centro violáceo o necrótico, ampolla | Urgencia | F1, p. 8: signos del loxoscelismo cutáneo |
| La IA no descarta araña de rincón, araña del trigo, murciélago o culebra (probabilidad media o alta) | Urgencia | F1, F7, F9, F4 |
| Lo mismo con probabilidad baja | Consulta en 24 h | Principio de precaución |
| Imagen insuficiente, no válida o confianza baja | Consulta en 24 h, no concluyente | Principio de precaución |
| Falla del análisis con IA | Consulta en 24 h, no concluyente | Principio de precaución |

## Cuidados mientras se consulta (`cuidados_por_contexto`)

| Contexto | Cuidado | Fuente |
|---|---|---|
| Todos | Lavar con agua y jabón | F1, p. 14 |
| Mordedura de mamífero | Lavar con abundante agua corriente y jabón al menos 10 minutos | F3 |
| Arañas | Frío local envuelto en un paño; reposo y elevación de la extremidad | F1, p. 11 y 14; F2 |
| Arañas | Araña viva en recipiente con tapa y algodón humedecido; muerta en recipiente seco; no aplastarla | F1, p. 14 |
| Arañas | Vigilar 48 h: fiebre, orina oscura o piel amarilla = emergencia | F1, p. 9 |
| Abeja o avispa | Retirar el aguijón raspando, sin pinzas ni presión; frío local | F5 |
| Culebra | Retirar anillos, limitar el movimiento, no intentar capturarla | F4 |
| Murciélago | No tocarlo ni intentar atraparlo | F9 |
| Perro, gato u otro mamífero | Averiguar la vacunación antirrábica del animal | F3 |
| Todos | Marcar el borde de la lesión con lápiz y anotar la hora | Apoyo al control de 24-48 h que pide F1, p. 9 |

**Nunca** se indican medicamentos, dosis ni tratamientos. Un filtro en `triage.py` elimina cualquier
mención que pudiera proponer la IA. F1 reserva el tratamiento exclusivamente al equipo de salud.

## Fichas de especies (`app/especies.py`, función "Identificar un animal")

| ID | Fuente | Se usa en |
|---|---|---|
| F11 | MINSAL. [*Enfermedad de Chagas: información a la comunidad*](https://diprece.minsal.cl/programas-de-salud/programas-enfermedades-transmisibles/chagas/informacion-a-la-comunidad-chagas/) | Vinchuca: zona endémica (Arica y Parinacota a O'Higgins, incluida la RM), hábitat y prevención |
| F12 | MINSAL. [*Eliminar los criaderos del mosquito Aedes aegypti*](https://www.minsal.cl/?p=141178) | Aedes: informar a la SEREMI de Salud; eliminar criaderos |
| F13 | MINSAL. [*ISP confirma Aedes aegypti en el aeropuerto de Santiago*](https://www.minsal.cl/?p=141031), 2026 | Aedes: regiones con presencia |
| F14 | SAG. [*Ficha de Vespula germanica*](https://www.sag.gob.cl/sites/default/files/vespula_germanica.pdf) | Chaqueta amarilla y avispa papelera: cómo distinguirlas; no manipular nidos; trampas |
| F15 | Boletín Chileno de Parasitología, 1998. [*Brotes de picaduras de escorpión*](https://search.bvsalud.org/gim/resource/es/lil-233097) | Escorpión: picaduras poco frecuentes en Chile; especies involucradas |
| F16 | [Meganoticias, 28-10-2026](https://www.meganoticias.cl/nacional/534987-tras-caso-en-coquimbo-que-hacer-ante-una-picadura-arana-de-rincon-28-10-2026.html) (prensa) | Araña tigre: inofensiva y depredadora natural de la araña de rincón |
| F1, F2 | Ver arriba | Araña de rincón: hábitat, prevención (camas a 10 cm del muro, no colgar ropa en paredes), llevar el ejemplar a urgencia |
| F7 | Ver arriba | Araña del trigo |

**Reglas de seguridad de la identificación** (`app/identificacion.py`, con pruebas en `tests/test_identificacion.py`):
- Si la IA no descarta la araña de rincón, la app la agrega como posibilidad y muestra la advertencia, aunque la especie más probable sea otra.
- La araña del trigo, la vinchuca y el Aedes aegypti generan siempre su advertencia cuando aparecen entre las posibilidades.
- A igual probabilidad, se muestra primero la especie más peligrosa.
- Ninguna ficha pide tomar o tocar al animal (lo verifica una prueba automática).
- Las fichas de pollito, tigre, tábano, pulga, chinche, hormiga, garrapata y cuncuna usan conocimiento general y no tienen fuente oficial específica: **conviene que las revise un profesional**.

## Mantención
- Revisar las fuentes una vez al año y ante cada alerta sanitaria nueva (por ejemplo, la expansión de Aedes aegypti).
- Si un profesional de la salud revisa el contenido, registrar aquí su nombre, la fecha y los cambios.
