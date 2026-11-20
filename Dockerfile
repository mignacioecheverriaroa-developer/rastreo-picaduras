# Imagen de producción de Rastreo de Picaduras
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RP_ENTORNO=produccion \
    RP_DIRECTORIO_DATOS=/datos

WORKDIR /app
RUN useradd --create-home --uid 10001 app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY static ./static
RUN mkdir -p /datos && chown app:app /datos

USER app
# Railway no admite VOLUME: el disco se monta en /datos desde el panel (o en docker-compose).
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import os,sys,urllib.request; sys.exit(0 if urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"8000\")}/api/salud').status == 200 else 1)"

# 1 proceso: el límite de análisis por IP vive en memoria. --proxy-headers para leer la IP real tras el proxy HTTPS.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*' --workers 1"]
