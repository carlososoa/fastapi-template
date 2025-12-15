from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la aplicación cargada desde variables de entorno.

    Contiene parámetros como la URL de la DB, claves, y configuración de storage.
    """

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_RELOAD: bool = False
    APP_WORKERS: int = 1
    APP_LOG_LEVEL: str = "info"
    APP_NAME: str = "Servicio"

    database_url: Optional[str] = None

    DB_USER: str | None = None
    DB_PASSWORD: str | None = None
    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_NAME: str | None = None

    # storage (por defecto local). Añade adaptadores externos en `app/adapters/` si los necesitas.
    STORAGE_DRIVER: str = "local"
    UPLOAD_ROOT: str = "storage"

    BACKEND_CORS_ORIGINS: List[str] = []
    # Postgres schema configurable (opcional). Si no se define, se usa el schema por defecto 'public'.
    POSTGRES_SCHEMA: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",  # sin prefijo
        extra="ignore",
        env_map={
            "database_url": "DATABASE_URL",
            "POSTGRES_SCHEMA": "POSTGRES_SCHEMA",
            "APP_HOST": "APP_HOST",
            "APP_PORT": "APP_PORT",
            "APP_RELOAD": "APP_RELOAD",
            "APP_WORKERS": "APP_WORKERS",
            "APP_LOG_LEVEL": "APP_LOG_LEVEL",
            "DB_USER": "DB_USER",
            "DB_PASSWORD": "DB_PASSWORD",
            "DB_HOST": "DB_HOST",
            "DB_PORT": "DB_PORT",
            "DB_NAME": "DB_NAME",
            "APP_NAME": "APP_NAME",
        },
    )


settings = Settings()
