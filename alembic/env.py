"""Alembic environment setup for migrations."""

import os
import sys
from logging.config import fileConfig
from urllib.parse import quote_plus

from sqlalchemy import create_engine, text
from alembic import context
from sqlalchemy import pool
import app.db.base_models

# Agregar raíz del proyecto al path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.core.config import settings
from app.db.base import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

schema_name = settings.POSTGRES_SCHEMA
target_metadata = Base.metadata


def include_my_schema_only(object, name, type_, reflected, compare_to):
    # permitir la tabla de migraciones
    if name == "alembic_version":
        return True

    if hasattr(object, "schema"):
        return object.schema == schema_name

    return False


def build_database_url():
    if settings.database_url:
        return settings.database_url

    user = quote_plus(str(settings.DB_USER or "postgres"))
    password = quote_plus(str(settings.DB_PASSWORD or "postgres"))
    host = settings.DB_HOST or "localhost"
    port = settings.DB_PORT or 5432
    dbname = settings.DB_NAME or "dms"

    return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"


db_url = build_database_url()
config.set_main_option("sqlalchemy.url", db_url)


def run_migrations_offline():
    context.configure(
        url=db_url,
        target_metadata=target_metadata,
        include_schemas=True,
        include_object=include_my_schema_only,
        compare_type=True,
        version_table="alembic_version",
        version_table_schema=schema_name,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_engine(db_url, poolclass=pool.NullPool)

    with engine.begin() as connection:
        # Crear schema
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}"'))
        print("DB:", connection.execute(text("select current_database()")).scalar())
        print("SCHEMA:", schema_name)

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
            compare_type=True,
            version_table="alembic_version",
            version_table_schema=schema_name,
        )

        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
