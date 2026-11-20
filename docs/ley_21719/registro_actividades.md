# Registro de actividades de tratamiento (RAT)

**Responsable:** [nombre o razón social], RUT [ ], domicilio [ ], contacto [correo de privacidad].
**Última revisión:** 12-11-2026.

## Actividad 1: orientación sobre picaduras y mordeduras

| Campo | Detalle |
|---|---|
| Finalidad | Entregar al usuario una orientación sobre la urgencia de consultar a un profesional de la salud y cuidados generales |
| Base de licitud | Consentimiento expreso del titular para datos sensibles. Consentimiento separado y opcional para el análisis con IA y la transferencia internacional |
| Titulares | Personas que usan la app, o la persona afectada cuando la usa su madre, padre o tutor (incluye menores) |
| Categorías de datos | **Sensibles (salud):** fotos de la lesión (y del control de seguimiento), síntomas, zona del cuerpo, tiempo de evolución, dolor, embarazo, notas libres, resultado. **Otros:** rango de edad, región (opcional), versión y fecha del consentimiento |
| Datos que NO se tratan | Nombre, RUT, correo, teléfono, ubicación precisa, dirección IP (solo se usa en memoria por 1 hora para limitar abusos), metadatos de las fotos |
| Origen | El propio titular o su representante |
| Destinatarios y encargados | (1) Anthropic, PBC: análisis de imagen, solo con consentimiento para la IA. (2) [Proveedor de hosting]: alojamiento |
| Transferencia internacional | Estados Unidos (proveedor de IA), con consentimiento expreso y específico y condiciones contractuales del proveedor |
| Plazo de conservación | 72 horas, con borrado automático. Supresión inmediata a solicitud. El proveedor de IA declara eliminar entradas y salidas dentro de 30 días, con excepciones legales y de su política de uso |
| Decisiones automatizadas | Sí: la recomendación se genera automáticamente. No produce efectos jurídicos. Se informa su lógica (`como-funciona.html`), es posible no usar la IA y siempre se deriva a un profesional |
| Medidas de seguridad | Cifrado en reposo de las fotos (Fernet), HTTPS, tokens guardados como hash SHA-256, CSP estricta, sin recursos de terceros en el navegador, registros técnicos sin datos de salud, borrado automático, ID de caso aleatorio |
| Ubicación de los datos | [País y región del hosting] |

## Actividad 2: preferencia de guía (en el dispositivo del usuario)

| Campo | Detalle |
|---|---|
| Finalidad | Recordar el guía elegido (personaje y nombre) |
| Datos | Tipo de guía, configuración del avatar y nombre elegido. **Solo si el usuario lo pide:** ID y token de acceso a su caso para el seguimiento. **No incluye fotos ni síntomas** |
| Dónde se guarda | Solo en el almacenamiento local del navegador del usuario; no se envía al servidor |
| Plazo | Hasta que el usuario lo cambie o borre los datos de su navegador |

## Actividad 3: identificar un animal en una foto

| Campo | Detalle |
|---|---|
| Finalidad | Indicar qué especie de araña, insecto u otro artrópodo podría aparecer en la foto y mostrar su ficha de prevención |
| Base de licitud | Consentimiento expreso y específico, marcado en la pantalla de identificación (incluye la transferencia internacional) |
| Titulares | Personas que usan la función. La foto normalmente no contiene datos personales; puede contenerlos de forma incidental (manos, personas, objetos del hogar) |
| Categorías de datos | Una foto de un animal. **No** se tratan datos de salud, síntomas ni identificadores |
| Origen | El propio usuario |
| Destinatarios y encargados | Google LLC (API de Gemini, **nivel gratuito**) si está configurada `GEMINI_API_KEY`; si no, Anthropic, PBC. En el nivel gratuito de Gemini, Google puede usar el contenido para mejorar sus productos y puede ser revisado por personas: por eso esta actividad **solo** envía fotos de animales, nunca datos de salud. La IA tiene instrucción de no analizar fotos con personas identificables o contenido inapropiado |
| Transferencia internacional | Estados Unidos (proveedor de IA), con consentimiento expreso y específico |
| Plazo de conservación | **Ninguno en nuestros sistemas:** la foto se procesa en memoria y se descarta al recibir la respuesta. No se crea caso ni se escribe en disco ni en registros. El proveedor de IA declara eliminar entradas y salidas dentro de 30 días, con excepciones legales y de su política de uso |
| Decisiones automatizadas | Sí, la identificación es automática y orientativa. No produce efectos jurídicos. Reglas fijas muestran siempre la advertencia de araña de rincón cuando la IA no la descarta |
| Medidas de seguridad | Eliminación de metadatos (incluido GPS), límite de solicitudes por IP en memoria, HTTPS, sin almacenamiento |

## Actividad 4: Plan con IA (suscripción mensual)

| Campo | Detalle |
|---|---|
| Finalidad | Verificar si existe un plan vigente y su cupo de análisis con IA; cumplir obligaciones tributarias y de consumidor |
| Base de licitud | Ejecución del contrato del plan |
| Titulares | Personas que contratan el Plan con IA |
| Categorías de datos | Hash del código del plan, estado, fechas del periodo, monto, contador de usos y referencia del pago. **Sin** nombre, correo, RUT ni IP, y **sin vínculo** con los casos de salud |
| Origen | El usuario (al contratar) y el proveedor de pagos (confirmación del pago) |
| Destinatarios | Proveedor de pagos (Mercado Pago o Flow, por definir), como responsable independiente de los datos de pago |
| Transferencia internacional | No, salvo la que realice el proveedor de pagos bajo su política |
| Plazo de conservación | Plan pendiente que se cancela: se borra. Registros de pagos: el plazo que exija la ley tributaria |
| Medidas de seguridad | El código solo se guarda en el teléfono; el servidor guarda su hash. Activación solo por confirmación del proveedor (en modo prueba, simulada y prohibida en producción) |

## Encargados de tratamiento

| Encargado | Servicio | País | Contrato o condiciones | Estado |
|---|---|---|---|---|
| Anthropic, PBC | API de IA para el análisis de imágenes (actividad 1; actividad 3 si no hay Gemini) | EE. UU. | Condiciones comerciales y DPA del proveedor | [Revisar y aceptar] |
| Google LLC | API de Gemini, nivel gratuito, solo fotos de animales (actividad 3) | EE. UU. | Condiciones de la API de Gemini (el nivel gratuito permite usar el contenido para mejorar productos) | Aceptadas al crear la clave |
| [Hosting] | Servidor y base de datos | [ ] | Contrato de encargo | [Pendiente] |
