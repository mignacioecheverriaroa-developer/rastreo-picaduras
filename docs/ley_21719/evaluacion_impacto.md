# Evaluación de impacto en protección de datos (art. 15 ter)

**Tratamiento evaluado:** orientación sobre picaduras y mordeduras con análisis de fotos por IA.
**Fecha:** 12-11-2026. **Próxima revisión:** antes del lanzamiento comercial y cada vez que cambie el tratamiento.

## 1. ¿Por qué se hace?
El tratamiento involucra **datos sensibles de salud**, **decisiones automatizadas** (una recomendación generada por
reglas y por IA) y potencialmente **muchos usuarios**. Además puede incluir **datos de menores de edad**. Aunque
la recomendación no produce efectos jurídicos, se hace la evaluación por precaución.

## 2. Descripción
1. El usuario acepta tres consentimientos obligatorios y uno opcional para la IA.
2. Con autorización para la IA, sube de 1 a 3 fotos. El servidor las valida, elimina metadatos, las reduce y las guarda cifradas.
3. El usuario responde un formulario cerrado de síntomas y, si quiere, agrega notas libres de hasta 300 caracteres.
4. Si hay autorización, las fotos y las respuestas se envían al proveedor de IA, que devuelve un análisis estructurado.
5. Las reglas de síntomas y los pisos de seguridad combinan todo en una recomendación, que siempre deriva a un profesional.
6. A las 72 horas todo se borra automáticamente.
7. **Función aparte, "Identificar un animal":** con un consentimiento específico, el usuario envía una foto de un
   animal. El servidor elimina metadatos, la envía al proveedor de IA (Gemini en su nivel gratuito, o Claude) y la
   descarta al recibir la respuesta. No se crea caso, no se guarda nada y no se piden datos de salud.

## 3. Necesidad y proporcionalidad
- Cada dato pedido cambia la recomendación: la zona del cuerpo, la edad y el embarazo modifican la urgencia, y la región indica la presencia de Aedes aegypti.
- Las fotos son necesarias para el análisis visual, y por eso solo se reciben con consentimiento para la IA.
- No se pide nada que identifique a la persona.
- El plazo de 72 horas permite volver a ver el resultado durante el periodo de vigilancia que indica la guía del MINSAL (24-48 h).

## 4. Riesgos y medidas

| # | Riesgo para las personas | Prob. | Impacto | Medidas | Riesgo residual |
|---|---|---|---|---|---|
| R1 | Acceso no autorizado a fotos o síntomas | Media | Alto | Cifrado en reposo, ID aleatorio, token secreto guardado como hash, mismo error si el caso no existe o el token es incorrecto, HTTPS, borrado a las 72 h | Bajo |
| R2 | Reidentificación por metadatos de la foto (GPS) | Alta sin medidas | Alto | Las fotos se recodifican y se eliminan todos los metadatos | Muy bajo |
| R3 | Reidentificación por el contenido de la foto (rostro, tatuajes) | Media | Medio | Aviso de no fotografiar rostros ni zonas íntimas; la IA marca esas imágenes como no válidas y no las describe | Bajo |
| R4 | Daño a la salud por una recomendación que subestime la gravedad | Baja | Muy alto | Las reglas mandan y la IA no puede bajar la urgencia; pisos de seguridad; mínimo "consultar a un médico"; fuentes del MINSAL; pruebas automáticas de las reglas; herramienta de evaluación | Bajo |
| R5 | Uso de los datos por el proveedor de IA para otros fines | Baja | Alto | Consentimiento específico; condiciones comerciales del proveedor (no entrenamiento, borrado en 30 días); evaluar retención cero | Bajo |
| R6 | Transferencia internacional sin garantías | Media | Medio | Consentimiento expreso y específico; condiciones contractuales; información clara en la política | Medio-bajo |
| R7 | Consentimiento no informado de menores | Media | Medio | Uso solo por un adulto o tutor; rangos de edad en lugar de fecha de nacimiento | Bajo |
| R8 | Imposibilidad de ejercer derechos por falta de identificación | Media | Bajo | Derechos de acceso, portabilidad y supresión ejercibles directamente en la app con el token del caso | Bajo |
| R9 | Inyección de instrucciones por las notas libres hacia la IA | Baja | Medio | Notas limitadas a 300 caracteres, sin `<` ni `>`, delimitadas como dato; salida con esquema cerrado; filtro de medicamentos | Bajo |
| R10 | Incidente de seguridad sin poder avisar a los afectados | Baja | Medio | Protocolo de incidentes con aviso en la app y en medios de alcance nacional | Medio-bajo |
| R11 | Que la identificación de un animal lleve a manipular una araña peligrosa o a subestimarla | Media | Alto | Ninguna ficha pide tocar al animal; la advertencia de araña de rincón aparece siempre que la IA no la descarta, por reglas fijas; a igual probabilidad gana la especie más peligrosa; aviso de que es orientativo | Bajo |
| R12 | Datos personales incidentales en la foto de un animal (personas, documentos), considerando que en el nivel gratuito de Gemini Google puede usar el contenido y revisarlo | Baja | Medio | Consentimiento específico que nombra al proveedor y advierte el uso para mejorar productos; aviso de fotografiar solo al animal; la IA marca esas fotos como no válidas; la foto no se guarda; **nunca** se envían a Gemini fotos de lesiones ni datos de salud (separación en el código, con pruebas) | Bajo |

## 5. Conclusión
Con las medidas implementadas, el riesgo residual es **aceptable**. Antes del lanzamiento comercial deben cerrarse
las acciones pendientes de [README.md](README.md), en especial los contratos con los encargados (R5, R6).
