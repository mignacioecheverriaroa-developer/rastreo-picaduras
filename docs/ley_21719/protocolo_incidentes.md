# Protocolo ante vulneraciones de seguridad

**Responsable del protocolo:** [nombre], [correo], [teléfono].

La ley exige informar a la Agencia de Protección de Datos Personales por los medios más expeditos posibles y sin
dilaciones indebidas. Cuando la vulneración afecta datos sensibles, también hay que avisar a los titulares; si no es
posible, mediante un aviso en medios de alcance nacional. Esta app trata datos sensibles de salud y no tiene datos de
contacto de los usuarios, así que **ambos avisos aplican siempre**.

## 1. Detectar y contener (primeras horas)
1. Registrar la hora de detección y quién la detectó.
2. Contener la vulneración:
   - **Clave filtrada** (`ANTHROPIC_API_KEY`, `RP_CLAVE_CIFRADO`, base de datos): revocarla y rotarla.
   - **Acceso indebido al servidor:** aislar el servidor, conservar los registros y cambiar todas las credenciales.
   - **Error de código que expone casos:** desactivar la ruta afectada o poner la app en mantención.
3. No borrar evidencia. Los casos se siguen borrando solos a las 72 horas, lo que limita el daño.

## 2. Evaluar
- ¿Qué datos se vieron afectados (fotos, síntomas, resultados) y cuántos casos?
- ¿Las fotos estaban cifradas y la clave se mantuvo segura? En ese caso el riesgo es menor, pero igual se informa.
- ¿Desde cuándo y hasta cuándo ocurrió?

## 3. Notificar
- **Agencia de Protección de Datos Personales:** sin dilaciones indebidas, informando la naturaleza del incidente, los datos y el número aproximado de personas afectadas, las consecuencias probables y las medidas adoptadas.
- **Titulares:**
  - Aviso visible en la app (banner en la pantalla de inicio) con lo ocurrido, los datos afectados, las medidas tomadas y el contacto.
  - Aviso en medios de alcance nacional cuando no sea posible notificar de otra forma.
- **Proveedores:** avisar al proveedor de IA o de hosting si el incidente los involucra.
- Si el responsable está obligado por la Ley N° 21.663 de ciberseguridad, reportar también por esa vía.

## 4. Cerrar y aprender
- Registrar el incidente: fecha, causa, alcance, notificaciones y medidas.
- Corregir la causa, agregar una prueba automática que la detecte y actualizar la evaluación de impacto.

## Registro de incidentes

| Fecha | Descripción | Datos afectados | Notificado a la Agencia | Aviso a titulares | Medidas |
|---|---|---|---|---|---|
| | | | | | |
