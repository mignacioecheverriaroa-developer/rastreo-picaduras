"""Validación y normalización de fotos.

Cada foto se decodifica de verdad (no se confía en la extensión ni en el content-type), se corrige
la orientación, se reduce de tamaño y se vuelve a codificar como JPEG. Al re-codificar se eliminan
todos los metadatos EXIF, incluida la ubicación GPS que traen las fotos de celular.
"""
import io
import uuid
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from app.cifrado import Cifrador

FORMATOS_ACEPTADOS = {"JPEG", "PNG", "WEBP", "MPO"}  # MPO = JPEG de algunas cámaras de celular
Image.MAX_IMAGE_PIXELS = 50_000_000  # evita "bombas de descompresión"


class ImagenInvalida(ValueError):
    pass


def normalizar(datos: bytes, lado_max: int) -> bytes:
    try:
        with Image.open(io.BytesIO(datos)) as img:
            if img.format not in FORMATOS_ACEPTADOS:
                raise ImagenInvalida("Formato no soportado. Usa JPG, PNG o WEBP.")
            img.load()
            img = ImageOps.exif_transpose(img)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as e:
        raise ImagenInvalida("El archivo no es una imagen válida.") from e

    if min(img.size) < 200:
        raise ImagenInvalida("La foto es demasiado pequeña para analizarla. Acércate más a la lesión.")

    img = img.convert("RGB")
    img.thumbnail((lado_max, lado_max), Image.Resampling.LANCZOS)
    salida = io.BytesIO()
    img.save(salida, format="JPEG", quality=90, optimize=True)  # sin exif=: se descartan metadatos
    return salida.getvalue()


def guardar(datos_normalizados: bytes, directorio: Path, cifrador: Cifrador) -> str:
    """Guarda con nombre aleatorio (nunca el del usuario) y cifrada si hay clave configurada."""
    nombre = f"{uuid.uuid4().hex}.jpg" + (".enc" if cifrador.activo else "")
    (directorio / nombre).write_bytes(cifrador.cifrar(datos_normalizados))
    return nombre


def leer(directorio: Path, nombre: str, cifrador: Cifrador) -> bytes:
    datos = (directorio / nombre).read_bytes()
    return cifrador.descifrar(datos) if nombre.endswith(".enc") else datos
