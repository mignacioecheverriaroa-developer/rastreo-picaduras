"""Proveedores de pago para el Plan con IA.

Hoy solo existe el proveedor simulado, para probar el flujo completo sin cobrar. Para cobrar de verdad hay que
implementar `ProveedorPago` con Mercado Pago (suscripciones / preapproval) o Flow, con la cuenta del responsable,
y activar la suscripción SOLO cuando el proveedor confirme el pago en su notificación (webhook), nunca desde el
navegador del usuario.
"""
from typing import Protocol

from app.config import Settings


class ProveedorPago(Protocol):
    nombre: str
    modo_prueba: bool

    def url_pago(self, suscripcion_id: str, monto_clp: int) -> str: ...


class PagoSimulado:
    nombre = "simulado"
    modo_prueba = True

    def url_pago(self, suscripcion_id: str, monto_clp: int) -> str:
        return "/pago-simulado.html"  # la página lee el código del teléfono: nunca va en la URL


class ConfiguracionPagoInvalida(RuntimeError):
    pass


def crear_proveedor(cfg: Settings) -> ProveedorPago | None:
    if not cfg.cobro_ia:
        return None
    if cfg.proveedor_pago == "simulado":
        if cfg.entorno == "produccion":
            raise ConfiguracionPagoInvalida(
                "RP_COBRO_IA está activo en producción con pagos simulados: configura un proveedor de pago real "
                "o desactiva el cobro")
        return PagoSimulado()
    raise ConfiguracionPagoInvalida(f"Proveedor de pago '{cfg.proveedor_pago}' aún no implementado")
