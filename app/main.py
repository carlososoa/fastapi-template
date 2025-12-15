from fastapi import FastAPI, HTTPException, Request
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog
import uuid
from prometheus_fastapi_instrumentator import Instrumentator
from app.api.v1.routers import infra
from app.core.config import settings
from app.core.logging_config import configure_logging
from app.core.config import settings


configure_logging()
log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


def create_app() -> FastAPI:
    """Crea y configura la instancia principal de FastAPI usada por la app."""

    app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["Content-Disposition", "Content-Length"],
    )

    # Routers
    
    app.include_router(infra.router, prefix="/v1")

    # Middleware de logging por request
    @app.middleware("http")
    async def log_requests(request, call_next):
        """
        Middleware global para registrar cada petición HTTP
        con logging estructurado (método, ruta y status code).
        """
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        response = None
        try:
            response = await call_next(request)
            return response
        finally:
            log.info(
                "request",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status=response.status_code if response else None,
            )

    return app


app = create_app()


def init_metrics(app: FastAPI) -> None:
    """
    Inicializa el middleware de Prometheus para exponer métricas
    de rendimiento y tráfico del servicio en /metrics.
    """
    (Instrumentator().instrument(app).expose(app, endpoint="/metrics"))


init_metrics(app)


# Mensajes visibles para consumidor
ERROR_MESSAGES = {
    400: "Solicitud inválida.",
    404: "Documento no encontrado o eliminado.",
    500: "Error interno al procesar la solicitud.",
}


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Devuelve el mensaje custom para el usuario y loguea correctamente."""

    msg = ERROR_MESSAGES.get(exc.status_code, "Error inesperado.")

    log.warning(
        "http_exception",
        status=exc.status_code,
        method=request.method,
        path=request.url.path,
        detail=str(exc.detail),
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": {"message": msg, "error_detail": exc.detail}},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Captura excepciones inesperadas y las loguea en JSON."""

    log.error(
        "unhandled_exception",
        method=request.method,
        path=request.url.path,
        exception=str(exc),
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={"detail": {"message": ERROR_MESSAGES[500]}},
    )
