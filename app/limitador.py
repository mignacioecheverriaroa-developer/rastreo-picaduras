"""Límite simple de análisis por IP (protege costos de IA). En memoria: sirve para un solo proceso.
Con varios servidores, reemplazar por Redis o por el rate limit del proxy/CDN."""
import time
from collections import defaultdict, deque
from threading import Lock


class LimitadorPorVentana:
    def __init__(self, maximo: int, ventana_segundos: int = 3600):
        self.maximo = maximo
        self.ventana = ventana_segundos
        self._eventos: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def permitir(self, clave: str) -> bool:
        ahora = time.monotonic()
        with self._lock:
            cola = self._eventos[clave]
            while cola and ahora - cola[0] > self.ventana:
                cola.popleft()
            if len(cola) >= self.maximo:
                return False
            cola.append(ahora)
            return True
