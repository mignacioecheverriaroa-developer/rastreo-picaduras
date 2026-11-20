"""Cifrado en reposo de las fotos (datos sensibles de salud, Ley 21.719).

Con RP_CLAVE_CIFRADO configurada, cada foto se guarda cifrada con Fernet (AES-128 en modo CBC + HMAC-SHA256).
En producción la clave es obligatoria. Generar una con:  python -m app.cifrado
"""
from cryptography.fernet import Fernet, InvalidToken


class ErrorCifrado(Exception):
    pass


class Cifrador:
    def __init__(self, clave: str | None):
        try:
            self._fernet = Fernet(clave.encode()) if clave else None
        except (ValueError, TypeError) as e:
            raise ErrorCifrado("RP_CLAVE_CIFRADO no es una clave Fernet válida") from e

    @property
    def activo(self) -> bool:
        return self._fernet is not None

    def cifrar(self, datos: bytes) -> bytes:
        return self._fernet.encrypt(datos) if self._fernet else datos

    def descifrar(self, datos: bytes) -> bytes:
        if not self._fernet:
            return datos
        try:
            return self._fernet.decrypt(datos)
        except InvalidToken as e:
            raise ErrorCifrado("No se pudo descifrar la foto (¿cambió la clave?)") from e


def generar_clave() -> str:
    return Fernet.generate_key().decode()


if __name__ == "__main__":
    print(generar_clave())
