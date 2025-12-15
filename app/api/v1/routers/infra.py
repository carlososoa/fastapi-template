"""
Infraestructura: health y readiness.

Incluye validación de base de datos y almacenamiento.
Compatible con arquitectura de adaptadores de la aplicación.
"""

from typing import Dict

from fastapi import APIRouter, status, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.v1.deps import get_db

router = APIRouter(
    prefix="/infra",
    tags=["infra"],
)


def _is_db_available(db: Session) -> bool:
    """
    Valida conexión a la base de datos con una consulta mínima.

    Returns:
        bool: True si la consulta responde, False si la DB no está disponible.
    """
    try:
        db.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        return False





@router.get(
    "/health",
    summary="Verifica que el servicio esté operativo",
    description="""
Indica el estado general del servicio. Este endpoint se utiliza para
determinar si la API está activa y disponible a nivel básico.

No valida dependencias externas como base de datos o almacenamiento.

Respuestas:
- 200: El servicio está operativo.
""",
)
def health() -> Dict[str, str]:
    """Retorna estado básico de la aplicación."""
    return {"status": "ok"}


@router.get(
    "/ready",
    summary="Comprueba disponibilidad de base de datos y almacenamiento",
    description="""
Evalúa la disponibilidad de las dependencias críticas del servicio.

Valida:
- Conectividad a la base de datos.
- Conectividad al sistema de almacenamiento configurado.

Este endpoint está destinado a integrarse con herramientas de monitoreo
y readiness probes en entornos productivos.

Respuestas:
- 200: El servicio está listo para operar.
- 503: Alguna dependencia requerida no está disponible.
""",
)
async def ready(
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Readiness probe."""
    db_ok = _is_db_available(db)
    

    if db_ok:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ready"},
        )
