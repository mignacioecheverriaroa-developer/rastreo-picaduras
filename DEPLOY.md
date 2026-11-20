# Publicar Rastreo de Picaduras

La app es un solo contenedor Docker. En producción necesita tres cosas:

1. **HTTPS.** La cámara del celular y la app instalable lo exigen, y la Ley 21.719 pide medidas de seguridad.
2. **Un disco persistente para `/datos`**, donde quedan las fotos cifradas durante 72 horas.
3. **PostgreSQL**, recomendado. Con un solo servidor también funciona SQLite dentro de `/datos`.

## 1. Antes de publicar

```bash
python -m app.cifrado         # genera RP_CLAVE_CIFRADO. Guárdala en un gestor de contraseñas.
```

Ten listos los datos del responsable para las variables `RP_RESPONSABLE_*` y `RP_CONTACTO_PRIVACIDAD`.

### Variables de entorno

| Variable | Obligatoria | Descripción |
|---|---|---|
| `RP_ENTORNO` | Sí | `produccion` (ya viene así en el Dockerfile) |
| `RP_CLAVE_CIFRADO` | **Sí** | Clave para cifrar las fotos. Sin ella, la app no arranca en producción |
| `ANTHROPIC_API_KEY` | Recomendada | Sin ella la app funciona solo con reglas de síntomas |
| `RP_URL_DB` | Recomendada | URL de PostgreSQL; acepta el formato `postgres://...` que entregan los hostings |
| `RP_RESPONSABLE_NOMBRE`, `RP_RESPONSABLE_RUT`, `RP_RESPONSABLE_DOMICILIO`, `RP_CONTACTO_PRIVACIDAD` | Sí, por Ley 21.719 | Se muestran en Privacidad y Términos |
| `RP_MODELO_IA` | No | Por defecto `claude-opus-5-5` |
| `RP_RETENCION_HORAS` | No | Por defecto 72 |
| `RP_ANALISIS_POR_HORA_POR_IP` | No | Por defecto 10; controla los costos de la IA |
| `GEMINI_API_KEY` | No | Identificación de animales con el nivel gratuito de Gemini (no recibe fotos de lesiones) |
| `RP_COBRO_IA` | No | `true` = el análisis de fotos con IA exige el Plan con IA |
| `RP_PRECIO_MENSUAL_CLP`, `RP_LIMITE_ANALISIS_MES`, `RP_DIAS_SUSCRIPCION` | No | Por defecto 1990, 30 y 30 |
| `RP_PROVEEDOR_PAGO` | Si cobras | `simulado` solo sirve para pruebas: **en producción la app se niega a arrancar con él** |

### Cobro real del Plan con IA

Antes de cobrar de verdad necesitas:

1. **Inicio de actividades en el SII** que cubra la venta de servicios digitales, y emitir boleta electrónica por cada pago.
2. **Una cuenta de cobro propia** en Mercado Pago (suscripciones / preapproval) o Flow (suscripciones). Se conecta
   implementando `ProveedorPago` en `app/pagos.py`: `url_pago()` crea el cobro en el proveedor y un webhook verificado
   con la firma del proveedor llama a `suscripciones.activar()`. Nunca actives un plan desde un parámetro de la URL de retorno.
3. Revisar con un abogado los términos del plan (derecho a retracto y devoluciones, Ley 19.496; ver Consulta 3).
4. Calcular el precio: cada análisis con Claude Opus cuesta aprox. CLP 60 (Sonnet, aprox. CLP 30), más la comisión del proveedor.

## 2. Opción A: plataforma administrada (la más simple)

Plataformas como Render, Railway o Fly.io aceptan un `Dockerfile`, entregan HTTPS automático y ofrecen
PostgreSQL y discos persistentes. Revisa en su sitio los planes y precios vigentes, y elige una región lo más cercana
posible a Chile.

1. Sube el proyecto a un repositorio privado de GitHub. El `.gitignore` ya excluye `.env` y los datos.
2. Crea un servicio web desde el repositorio, usando el `Dockerfile`.
3. Crea una base PostgreSQL y copia su URL en `RP_URL_DB`.
4. Agrega un **disco persistente montado en `/datos`**.
5. Carga las variables de entorno de la tabla anterior.
6. Configura **una sola instancia**: el límite por IP vive en memoria.
7. Opcional: conecta tu dominio. La plataforma emite el certificado HTTPS.

## 3. Opción B: servidor propio (VPS)

```bash
cp .env.example .env               # completa las variables y agrega RP_DB_PASSWORD
docker compose up -d --build       # levanta PostgreSQL + la app en 127.0.0.1:8000
```

Delante pon un proxy con HTTPS automático, por ejemplo Caddy (`/etc/caddy/Caddyfile`):

```
tudominio.cl {
    reverse_proxy 127.0.0.1:8000
}
```

## 4. Después de publicar

- [ ] `https://tudominio.cl/api/salud` responde `{"ok": true, "analisis_ia": true}`.
- [ ] Hacer un caso completo desde el celular: guía, permisos, foto, síntomas, resultado, descargar datos y borrar.
- [ ] Privacidad y Términos muestran los datos reales del responsable, sin "[PENDIENTE]".
- [ ] La app se puede instalar en el celular con "Agregar a pantalla de inicio".
- [ ] Configurar en la consola de Anthropic un **límite de gasto mensual**.
- [ ] Revisar la lista de [docs/ley_21719/README.md](docs/ley_21719/README.md).

## 5. Operación

- **Respaldos:** no respaldes las fotos; se borran a las 72 horas por diseño. La base solo tiene casos de las últimas 72 horas.
- **Rotar la clave de cifrado:** al cambiarla, las fotos de los casos abiertos dejan de poder leerse. Hazlo en un horario de poco uso y esos casos expirarán solos.
- **Registros:** la app no escribe fotos ni síntomas en los registros. No actives un modo de registro que guarde el contenido de las peticiones.
- **Derechos de los titulares:** `python herramientas/admin.py bloquear|desbloquear|borrar <id8>`.
- **Incidentes:** sigue [docs/ley_21719/protocolo_incidentes.md](docs/ley_21719/protocolo_incidentes.md).
