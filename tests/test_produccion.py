"""Compatibilidad con PostgreSQL y configuración de producción."""
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.config import Settings
from app.db import Caso


def test_esquema_compila_para_postgresql():
    ddl = str(CreateTable(Caso.__table__).compile(dialect=postgresql.dialect()))
    for columna in ("token_hash", "consentimiento_ia", "bloqueado", "fotos JSON", "TIMESTAMP WITH TIME ZONE"):
        assert columna in ddl, columna


def test_url_de_hosting_se_normaliza_al_driver_psycopg(tmp_path):
    for url in ("postgres://u:c@h:5432/db", "postgresql://u:c@h:5432/db"):
        assert Settings(directorio_datos=tmp_path, RP_URL_DB=url).url_db == "postgresql+psycopg://u:c@h:5432/db"
    assert Settings(directorio_datos=tmp_path).url_db.startswith("sqlite:///")
