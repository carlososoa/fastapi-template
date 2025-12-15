from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
import urllib.parse

from app.core.config import settings


def build_database_url() -> str:
    # Si DATABASE_URL está definida, usarla tal cual (prioridad)
    if settings.database_url:
        return settings.database_url

    # Si no, intentar construirla desde componentes
    user = settings.DB_USER or "postgres"
    password = settings.DB_PASSWORD or "postgres"
    host = settings.DB_HOST or "localhost"
    port = settings.DB_PORT or 5432
    dbname = settings.DB_NAME or "dms"

    # Escapar usuario/clave por si tienen caracteres especiales
    user_enc = urllib.parse.quote_plus(str(user))
    password_enc = urllib.parse.quote_plus(str(password))

    return f"postgresql://{user_enc}:{password_enc}@{host}:{port}/{dbname}"


DATABASE_URL = build_database_url()


engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Ensure Postgres schema exists and set connection search_path when applicable
try:
    if settings.POSTGRES_SCHEMA and settings.POSTGRES_SCHEMA != "public":
        with engine.connect() as conn:
            conn.execute(
                text(f'CREATE SCHEMA IF NOT EXISTS "{settings.POSTGRES_SCHEMA}"')
            )
            conn.commit()
except Exception:
    # Fail-safe: don't break application if schema creation can't run here
    pass


@event.listens_for(engine, "connect")
def _set_search_path(dbapi_connection, connection_record):
    """Set the search_path so unqualified table references use the configured schema."""
    try:
        if engine.dialect.name == "postgresql":
            cursor = dbapi_connection.cursor()
            cursor.execute(f'SET search_path TO "{settings.POSTGRES_SCHEMA}", public')
            cursor.close()
    except Exception:
        # Not a Postgres connection or unable to set search_path; ignore silently
        pass


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Dependencia de FastAPI
def get_db():
    """Dependencia de FastAPI para obtener una sesión de BD.

    Yields una sesión SQLAlchemy y se encarga de cerrarla al finalizar.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
