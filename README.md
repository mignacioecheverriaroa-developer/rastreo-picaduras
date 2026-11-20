# Rastreo de Picaduras

Web app móvil de **orientación** (no de diagnóstico) para lesiones de piel causadas por insectos, arácnidos y
animales presentes en Chile, incluidos los domésticos. También distingue moretones, alergias e infecciones.
La foto va primero, después los síntomas, y la IA revisa la imagen buscando en detalle los signos de
**araña de rincón** (*Loxosceles laeta*). El resultado siempre es una recomendación de atención médica, con
cuatro niveles de urgencia.

## La experiencia

1. **Elige a tu guía**: un avatar humano que diseñas tú (piel, pelo, accesorios, polera y nombre), Pita,
   la Dra. Ana, Toby el perro, Michi la gata o la Chinita. Se recuerda en el dispositivo.
2. **Inicio en formato conversación**: el guía explica qué hace, muestra el aviso del 131, pide tres permisos
   obligatorios y uno **opcional para la IA**. Sin el permiso de IA no se envían fotos y la orientación usa solo
   las respuestas, con un piso más prudente.
3. **Foto primero** (hasta 3) y luego **síntomas tocando opciones**: "¿viste al bicho?" con personajes,
   zona, síntomas locales y generales. Si se marca un síntoma de riesgo vital, aparece al instante un aviso
   para llamar al 131.
4. **Resultado**: tarjeta de urgencia con el guía (cambia de expresión si es serio), causa compatible con
   medidor orientativo, señales de araña de rincón revisadas, motivos, cuidados según el bicho o animal
   (basados en el MINSAL), fuentes usadas, contactos y botones para **descargar** o **borrar** los datos.
5. **Seguimiento a las 12-24 h**: el usuario puede guardar el acceso a su caso en el teléfono, agregar un
   recordatorio al calendario y volver con una foto nueva. La IA compara ambas fotos (tamaño, color, marca de
   lápiz, signos de araña de rincón) y la urgencia **nunca baja** respecto de la revisión anterior.
6. **Urgencias cercanas**: un botón abre el mapa del teléfono con servicios de urgencia o centros de salud
   cercanos, sin enviar la ubicación a la app.
7. **Identificar un animal**: el usuario fotografía una araña o un insecto (sin tocarlo) y la app sugiere
   qué especie de Chile podría ser, con su ficha: nivel de peligro, cómo reconocerla, dónde vive, qué hacer si
   la encuentras, qué hacer si pica y cómo prevenir, con fuentes. Si no se puede descartar la araña de rincón,
   la advertencia aparece siempre. La foto **no se guarda**. Las 19 fichas también se pueden ver sin foto.
   **Gratis con Gemini:** si pones `GEMINI_API_KEY` (aistudio.google.com) esta función usa el nivel gratuito de
   Google. Solo recibe fotos de animales; las fotos de lesiones nunca van a Gemini, porque en el nivel gratuito
   Google puede usar el contenido para mejorar sus productos.
8. **App instalable** en el celular, con una pantalla de emergencia (131, Salud Responde, CITUC) que funciona
   sin internet.

Todos los guías dan exactamente la misma recomendación: el personaje nunca suaviza una alerta. La araña
de rincón, la del trigo y el murciélago siempre llevan un signo de alerta.

## Cómo decide la app

```
Foto(s) ──► normalización (sin EXIF/GPS) ──┐
                                           ├─► IA de visión (salida JSON validada) ──┐
Síntomas ──► validación contra catálogo ───┘                                         ├─► urgencia final = la MAYOR
           └──────────────► reglas determinísticas de alarma ───────────────────────┘    + pisos de seguridad
```

1. **Las reglas mandan.** Los signos de alarma (dificultad para respirar, orina oscura, contacto con
   murciélago, etc.) fijan una urgencia mínima. La IA puede **subirla, nunca bajarla**.
2. **Pisos de seguridad sobre la imagen.** Si la foto muestra cualquier signo clave de loxoscelismo, o la IA
   no descarta araña de rincón, del trigo, murciélago o culebra, la urgencia sube aunque la IA diga "leve".
3. **Si la IA falla** (no hay clave, error, rechazo o imagen mala) igual se entrega un resultado basado en
   reglas, con piso de "consulta en 24 h", y se le dice al usuario que no fue concluyente.
4. **Nunca se indican medicamentos ni dosis.** Hay un filtro que los elimina aunque la IA los proponga.
5. El nivel más bajo igual es "Consulta a un médico para confirmar".

### Plan con IA (suscripción mensual)

Con `RP_COBRO_IA=true`, la revisión de fotos con Claude exige un plan vigente ($1.990 al mes, hasta 30 análisis
por periodo, configurable). **Lo que protege la salud nunca se cobra:** síntomas, urgencia, fichas, urgencias
cercanas y la pantalla de emergencia funcionan siempre. Sin plan, el resultado igual se entrega con las reglas y
un aviso para ver el plan. El cupo solo se descuenta cuando la IA de verdad entregó un análisis.

El plan es anónimo: la app guarda un código en el teléfono (`localStorage`), lo envía en el encabezado
`X-Suscripcion` y el servidor solo guarda su hash. La identificación de animales con Gemini gratis no requiere plan.

Para probarlo, `.env` trae `RP_PROVEEDOR_PAGO=simulado`: el botón de pago lleva a una página de prueba que no cobra.
En producción la app no arranca con pagos simulados; hay que conectar un proveedor real (ver DEPLOY.md).

## Estructura

| Archivo | Responsabilidad |
|---|---|
| `app/catalogo.py` | **Fuente única de verdad**: especies de Chile, síntomas, opciones y contactos |
| `app/especies.py` | Fichas de arañas, insectos y otros artrópodos de Chile para "Identificar un animal", con fuentes |
| `app/identificador_gemini.py` | Identificación con Gemini (nivel gratuito), con cambio automático de modelo si uno se agota |
| `app/identificacion.py` | Reglas fijas de seguridad del resultado de identificación (advertencia de araña de rincón) |
| `app/triage.py` | Reglas de alarma y combinación con la IA (lo que más debe revisar un médico) |
| `app/prompts.py` | Prompt de sistema y esquema JSON, generados desde el catálogo |
| `app/analizador.py` | Llamada a la IA de visión (intercambiable y simulable en tests) |
| `app/imagenes.py` | Valida que sea imagen real, corrige orientación, reduce tamaño y borra metadatos |
| `app/servicios.py` | Casos de uso: crear, analizar, borrar, purgar vencidos |
| `app/api.py` | Rutas HTTP |
| `app/db.py` | Modelo `Caso` (sin nombre, RUT, correo ni IP) |
| `static/index.html`, `app.js`, `app.css` | Interfaz móvil sin frameworks, compatible con una CSP estricta |
| `static/avatares.js` | Personajes en SVG. **Generado**: no editar a mano |
| `static/fuentes/` | Fredoka y Nunito alojadas localmente (licencia SIL OFL); no se llama a Google |
| `static/privacidad.html` | Borrador de política de privacidad y términos |
| `herramientas/` | `personajes.py` (dibujos) y `exportar_personajes.py`, que regenera `avatares.js` |
| `app/cifrado.py` | Cifrado en reposo de las fotos (obligatorio en producción) |
| `static/privacidad.html`, `terminos.html`, `como-funciona.html` | Política de privacidad, términos y uso previsto, y la lógica de la recomendación |
| `static/sw.js`, `manifest.webmanifest`, `offline.html` | App instalable y pantalla de emergencia sin conexión |
| `herramientas/evaluar.py` | Mide el análisis visual con fotos etiquetadas (sensibilidad para araña de rincón) |
| `herramientas/admin.py` | Bloquear o borrar casos a pedido del titular |
| `docs/fuentes_clinicas.md` | **Trazabilidad clínica**: cada regla y cada cuidado con su fuente oficial |
| `docs/ley_21719/` | Cumplimiento: registro de actividades, evaluación de impacto, incidentes y derechos |
| `docs/sercotec/` | Consultas preparadas y `paquete_revision_legal.pdf` para la asesoría legal gratuita |
| `Dockerfile`, `docker-compose.yml`, `DEPLOY.md` | Publicación en producción |
| `tests/` | 114 tests: reglas clínicas, cuidados, identificación, plan con IA, privacidad, cifrado, interfaz, producción y evaluación |

## Instalación (Windows)

```powershell
cd rastreo_picaduras
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env     # y pega tu ANTHROPIC_API_KEY en .env
pytest                     # los 114 tests deben pasar
uvicorn app.main:app --reload
```

Abre http://localhost:8000. La documentación de la API está en http://localhost:8000/api/docs.

Sin `ANTHROPIC_API_KEY` la app funciona igual, pero solo con reglas de síntomas.

Para probarla desde el celular en tu misma red WiFi: `uvicorn app.main:app --host 0.0.0.0`. Ojo: la
cámara del navegador exige HTTPS fuera de `localhost`, así que para una prueba real usa un túnel
(por ejemplo Cloudflare Tunnel) o despliega en un servidor.

## API

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/api/catalogo` | Opciones del formulario y contactos |
| `POST` | `/api/casos` | Paso 1: `consentimiento=true`, `consentimiento_ia` y, si es `true`, `fotos` (1 a 3) → `{id, token}` |
| `POST` | `/api/casos/{id}/analisis` | Paso 2: síntomas (JSON) → recomendación |
| `GET` | `/api/casos/{id}` | Ver el resultado |
| `GET` | `/api/casos/{id}/exportar` | Descargar todos los datos del caso (acceso y portabilidad) |
| `POST` | `/api/casos/{id}/seguimiento` | Control a las 12-24 h: `datos` (JSON) y, con IA, `fotos` → recomendación |
| `GET` | `/api/casos/{id}/fotos/{n}` | Foto de la primera revisión, para compararla |
| `GET` | `/api/especies` | Fichas de especies (sin foto ni IA) |
| `POST` | `/api/identificar` | `foto` y `consentimiento_ia=true` → especie posible y ficha. No guarda nada |
| `GET` | `/api/legal` | Datos del responsable para las páginas legales |
| `DELETE` | `/api/casos/{id}` | Borrar fotos y datos de inmediato |
| `POST` | `/api/suscripcion` | Crea un plan pendiente → `{codigo, url_pago}` |
| `GET` | `/api/suscripcion` | Estado del plan (encabezado `X-Suscripcion`) |
| `POST` | `/api/suscripcion/cancelar` | No renovar; se puede usar hasta el fin del periodo |
| `POST` | `/api/pagos/simulado/confirmar` | Solo en modo prueba: aprueba el pago |

Las rutas de un caso exigen el encabezado `X-Caso-Token`. Solo se guarda el hash del token.

## Cambiar o agregar personajes

Edita `herramientas/personajes.py` y luego ejecuta `python herramientas/exportar_personajes.py`. El
avatar humano se arma con valores de listas cerradas: lo que viene del almacenamiento del navegador se
valida antes de dibujarse.

## Seguridad y privacidad implementadas

- Las fotos se decodifican y se vuelven a codificar: no se aceptan archivos que no sean imágenes, se
  eliminan los metadatos EXIF (incluida la ubicación GPS) y nunca se usa el nombre de archivo del usuario.
- Los casos usan ID aleatorio y token secreto: no se pueden recorrer ni ver los de otra persona.
- Se borran solos a las 72 h (configurable) y el usuario puede borrarlos antes.
- Consentimiento explícito de 4 puntos, con la versión aceptada guardada en cada caso.
- Límite de análisis por IP (para controlar costos de IA) y cabeceras de seguridad (CSP, no-store, etc.).
- La IA solo puede responder dentro de un catálogo cerrado de causas presentes en Chile.
- En el navegador solo se guarda el guía elegido; nunca fotos ni síntomas. Todo texto del usuario o del
  servidor se muestra como texto, nunca como HTML.

## Ley 21.719 y fuentes clínicas

- La Ley 21.719 se aplica como estándar desde ya: ver [docs/ley_21719/README.md](docs/ley_21719/README.md),
  con la lista de lo implementado y de lo pendiente para el responsable.
- Todo el contenido clínico sale de fuentes oficiales y publicaciones médicas chilenas: ver
  [docs/fuentes_clinicas.md](docs/fuentes_clinicas.md). Cualquier cambio en las reglas debe actualizarse ahí.
- Para publicar: [DEPLOY.md](DEPLOY.md).

## Antes de lanzar

1. **Responsable:** configura `RP_RESPONSABLE_*` y `RP_CONTACTO_PRIVACIDAD`, y completa los `[PENDIENTE]`
   de `privacidad.html` (hosting) y `terminos.html` (precio).
2. **IA real:** pon `ANTHROPIC_API_KEY` y fija un límite de gasto mensual en la consola de Anthropic.
3. **Evaluación:** corre `herramientas/evaluar.py` con fotos que tengas autorización para usar. La meta es
   **0 lesiones peligrosas subestimadas**.
4. **Revisión legal gratuita:** lleva `docs/ley_21719/`, `privacidad.html` y `terminos.html` a la
   [Asesoría legal virtual de Sercotec](https://www.ventanillaunicasocial.gob.cl/ficha/162/asesoria-legal-virtual)
   o a una clínica jurídica universitaria para emprendedores.
5. **Revisión clínica, cuando sea posible:** cualquier profesional de la salud dispuesto a revisar
   `docs/fuentes_clinicas.md` aporta mucho. Registra su revisión en ese documento.
6. **Piloto:** lanza primero con pocos usuarios y gratis, y revisa los casos subestimados antes de escalar.
7. **Publicación:** sigue [DEPLOY.md](DEPLOY.md).

## Próximas mejoras sugeridas

- **Seguimiento en el tiempo**: subir una nueva foto a las 12 o 24 h y comparar si la lesión crece. Es lo
  que más ayuda con la araña de rincón, cuya lesión evoluciona en días.
- Mostrar el centro de urgencia más cercano.
