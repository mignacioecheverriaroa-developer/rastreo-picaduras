# Procedimiento para atender los derechos de los titulares

**Plazos:** responder dentro de **30 días corridos**, prorrogables una vez por igual plazo informando el motivo.
El **bloqueo temporal** se aplica dentro de **2 días hábiles**. Si se rechaza una solicitud, se informa por escrito el
motivo y que el titular puede reclamar ante la Agencia de Protección de Datos Personales.

## Cómo se identifica al titular
La app no pide datos de identidad. El titular acredita su caso con la clave secreta (token) que quedó en el
dispositivo con que lo creó. Sin esa clave no se entrega ni se modifica ningún caso, para no exponer datos de salud a
terceros. Los casos se borran solos a las 72 horas, así que después de ese plazo ya no existen datos que entregar.

| Derecho | Cómo se ejerce | Qué hace el sistema |
|---|---|---|
| **Acceso** | Botón "Descargar mis datos" en el resultado | Entrega un JSON con todo lo guardado (`GET /api/casos/{id}/exportar`) |
| **Portabilidad** | Mismo botón | El JSON es estructurado, de uso común y de lectura mecánica, e incluye las fotos |
| **Supresión** | Botón "Borrar mis datos ahora" | Elimina el registro y las fotos de inmediato (`DELETE /api/casos/{id}`) |
| **Retiro del consentimiento** | Mismo botón | Igual que la supresión. No afecta el tratamiento hecho antes del retiro |
| **Rectificación** | Correo de privacidad, o crear un caso nuevo con los datos correctos | Un caso analizado no se modifica, para mantener la coherencia del resultado. Se ofrece borrarlo y crear otro |
| **Oposición** | Correo de privacidad o borrar el caso | Se deja de tratar el caso (supresión) |
| **Oposición a decisiones automatizadas** | No autorizar la IA; pedir una explicación por correo | Sin IA, la orientación usa solo reglas públicas. A pedido se explica cómo se generó el resultado, a partir de los motivos guardados |
| **Bloqueo temporal** | Correo de privacidad con el ID del caso | Se marca el caso para no tratarlo (no se reanaliza ni se exporta a terceros) mientras se resuelve |

## Registro de solicitudes

| Fecha | ID del caso (primeros 8 caracteres) | Derecho | Respuesta | Fecha de respuesta |
|---|---|---|---|---|
| | | | | |
