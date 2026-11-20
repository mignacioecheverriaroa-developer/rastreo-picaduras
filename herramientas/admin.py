"""Tareas de administración para atender derechos de los titulares (Ley 21.719).

Uso (desde la carpeta del proyecto):
  python herramientas/admin.py bloquear <primeros-8-caracteres-del-id>
  python herramientas/admin.py desbloquear <id8>
  python herramientas/admin.py borrar <id8>
  python herramientas/admin.py purgar          # borra los casos vencidos ahora
No muestra fotos ni síntomas: solo el estado del caso.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402

from app import servicios  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db import BaseDatos, Caso  # noqa: E402


def buscar(db, prefijo: str) -> Caso:
    casos = db.scalars(select(Caso).where(Caso.id.startswith(prefijo))).all()
    if len(casos) != 1:
        sys.exit(f"Se encontraron {len(casos)} casos con ese prefijo; usa más caracteres.")
    return casos[0]


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in {"bloquear", "desbloquear", "borrar", "purgar"}:
        sys.exit(__doc__)
    cfg = get_settings()
    with BaseDatos(cfg.url_db).sesiones() as db:
        if argv[0] == "purgar":
            print(f"Casos vencidos borrados: {servicios.purgar_vencidos(db, cfg)}")
            return
        if len(argv) < 2:
            sys.exit("Falta el ID del caso.")
        caso = buscar(db, argv[1])
        if argv[0] == "borrar":
            servicios.borrar_caso(db, cfg, caso)
            print(f"Caso {caso.id[:8]} borrado (registro y fotos).")
        else:
            caso.bloqueado = argv[0] == "bloquear"
            db.commit()
            print(f"Caso {caso.id[:8]}: bloqueado={caso.bloqueado}")


if __name__ == "__main__":
    main(sys.argv[1:])
