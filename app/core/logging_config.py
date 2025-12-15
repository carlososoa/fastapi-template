"""
Configuración centralizada de logging estructurado en JSON para la API.

Esta configuración usa structlog para emitir logs enriquecidos y parseables,
compatibles con herramientas como ELK, Loki, Splunk y Datadog.
"""

import logging
import sys
import structlog


def configure_logging() -> None:
    """
    Inicializa configuración de logging en formato JSON.

    Se usa structlog como capa superior para enriquecer el log con contexto,
    timestamps y fields estructurados. El formato es homogéneo en todos los
    módulos de la aplicación.
    """

    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            timestamper,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        cache_logger_on_first_use=True,
    )

    # Configura logging estándar para que no interfiera
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )
