# Cumplimiento de la Ley N° 21.719: Rastreo de Picaduras

**Decisión del proyecto:** la Ley 21.719 se aplica como estándar obligatorio desde ya, sin esperar su entrada en
vigencia. Al 12-11-2026, el proyecto que la posterga al 15-10-2027 sigue en trámite. Mientras no se publique, la
fecha legal vigente es el 1-12-2026.

Estos documentos son internos. Deben estar disponibles para la Agencia de Protección de Datos Personales si los
solicita, y se revisan cada vez que cambia el tratamiento (nuevos datos, nuevo proveedor, nueva finalidad).

| Documento | Para qué sirve |
|---|---|
| [registro_actividades.md](registro_actividades.md) | Qué datos se tratan, para qué, con quién y por cuánto tiempo (RAT) |
| [evaluacion_impacto.md](evaluacion_impacto.md) | Evaluación de impacto previa: riesgos para las personas y medidas (art. 15 ter) |
| [protocolo_incidentes.md](protocolo_incidentes.md) | Qué hacer ante una vulneración de seguridad |
| [procedimiento_derechos.md](procedimiento_derechos.md) | Cómo se atienden los derechos de acceso, rectificación, supresión, oposición, portabilidad y bloqueo |

## Lista de verificación

### Implementado en el código
- [x] **Consentimiento expreso** para datos de salud, con versión y fecha guardadas (`Caso.version_consentimiento`, `creado_en`).
- [x] **Consentimiento separado y opcional para la IA.** Sin él no se reciben fotos (`consentimiento_ia`).
- [x] **Minimización**: sin nombre, RUT, correo, teléfono ni IP guardada; se eliminan los metadatos EXIF y GPS de las fotos.
- [x] **Limitación del plazo**: borrado automático a las 72 h (`RP_RETENCION_HORAS`), sin respaldos de fotos.
- [x] **Seguridad**: fotos cifradas en reposo, obligatorio en producción (`RP_CLAVE_CIFRADO`); tokens guardados como hash; CSP estricta; sin terceros en el navegador; registros sin datos de salud.
- [x] **Acceso y portabilidad**: `GET /api/casos/{id}/exportar` (JSON con todo lo guardado) y botón "Descargar mis datos".
- [x] **Supresión y retiro del consentimiento**: `DELETE /api/casos/{id}` y botón "Borrar mis datos ahora".
- [x] **Transparencia sobre la decisión automatizada**: página `como-funciona.html`, motivos visibles en cada resultado y opción de no usar IA.
- [x] **Deber de información**: `privacidad.html` y `terminos.html`, con los datos del responsable configurables (`RP_RESPONSABLE_*`).
- [x] **Niñas, niños y adolescentes**: uso solo por un adulto o tutor responsable.

### Pendiente (acciones del responsable)
- [ ] Completar `RP_RESPONSABLE_NOMBRE`, `RP_RESPONSABLE_RUT`, `RP_RESPONSABLE_DOMICILIO` y `RP_CONTACTO_PRIVACIDAD`.
- [ ] Completar en `privacidad.html` el proveedor de hosting y su país, y en `terminos.html` el precio.
- [ ] Revisar y aceptar las condiciones comerciales y el anexo de tratamiento de datos (DPA) del proveedor de IA, y evaluar solicitar retención cero.
- [ ] Firmar un contrato de encargo con el proveedor de hosting que incluya las obligaciones de seguridad y confidencialidad.
- [ ] Habilitar el correo de privacidad y revisar la bandeja al menos cada semana.
- [ ] Revisión gratuita de estos documentos en la [Asesoría legal virtual de Sercotec](https://www.ventanillaunicasocial.gob.cl/ficha/162/asesoria-legal-virtual).
- [ ] Revisar este cumplimiento cuando la Agencia publique sus instrucciones generales y la lista de tratamientos que requieren evaluación de impacto.
