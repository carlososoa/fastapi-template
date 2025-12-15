# fastapi-template — Plantilla FastAPI con PostgreSQL y Alembic

Plantilla para iniciar microservicios con FastAPI, PostgreSQL y migraciones con Alembic.
Incluye configuración de logging estructurado, soporte de almacenamiento local y estructura lista para desarrollar.

**Resumen rápido**
- Código principal: `app/`
- Entrada recomendada: `run.py` (lee `.env` y configura la app)
- Migraciones: `alembic/` (usar Alembic para crear/actualizar schema y tablas)
# fastapi-template — Plantilla FastAPI con PostgreSQL y Alembic

Plantilla minimalista para arrancar microservicios con FastAPI, SQLAlchemy y migraciones gestionadas por Alembic.
Está pensada para trabajar rápido con base de datos PostgreSQL, logging estructurado y un driver de almacenamiento local por defecto.

**Tecnologías incluidas**
- Python 3.10+
- FastAPI
- SQLAlchemy (ORM)
- Alembic (migraciones)
- Uvicorn (servidor ASGI)
- structlog (logging estructurado)
- prometheus-fastapi-instrumentator (métricas)

**Resumen rápido**
- Código principal: `app/`
- Archivo de arranque recomendado: `run.py` (lee variables desde `.env`)
- Migraciones: `alembic/`

## Requisitos
- Python 3.10+
- PostgreSQL (local, contenedor o remoto)
- Git

## Clonar

```bash
git clone <repo-url>
cd fastapi-template
```

## Preparar entorno virtual e instalar dependencias

Windows (PowerShell):

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Linux / macOS:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Variables de entorno (.env)

Copia `.env.example` a `.env` y adapta valores para tu entorno.
Ejemplo mínimo:

```env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/project_db
# Alternativa: definir por partes (DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME)
POSTGRES_SCHEMA=        # Opcional: nombre de schema en Postgres (p. ej. my_schema)
STORAGE_DRIVER=local
UPLOAD_ROOT=storage
APP_HOST=0.0.0.0
APP_PORT=8000
APP_RELOAD=False
APP_WORKERS=1
APP_LOG_LEVEL=info
BACKEND_CORS_ORIGINS=
```

Notas:
- `DATABASE_URL` tiene prioridad si está definida.
- `DB_NAME` debe existir; Alembic crea tablas/schema si la cuenta tiene permisos.
- `POSTGRES_SCHEMA` es opcional; si no se define se usará el schema por defecto (`public`).

## Migraciones (Alembic)

Genera y aplica migraciones:

```bash
alembic revision --autogenerate -m "descripcion"
alembic upgrade head
```

Importante: para que Alembic detecte modelos nuevos, impórtalos en `app/db/base_models.py`.

## Storage

- La plantilla provee soporte de almacenamiento local por defecto (espera adaptadores en `app/adapters/`).
- Si necesitas otro backend (S3, Azure, GCS, etc.), añade tu adaptador en `app/adapters/` y la dependencia correspondiente en `requirements.txt`.

## Ejecutar la aplicación

Se recomienda usar el script central `run.py` que carga la configuración desde `.env`:

```bash
python run.py
```

La documentación automática estará disponible en `/docs` y `/redoc`.

> Nota: evitar usar `uvicorn app.main:app` directamente para no omitir la configuración centralizada.

## Estructura principal

- `app/` — aplicación FastAPI (rutas, modelos, servicios)
- `alembic/` — migraciones
- `run.py` — arranque recomendado
- `requirements.txt` — dependencias

## Tests

Ejecuta:

```bash
pytest -q
```

Revisa `tests/conftest.py` para configuración de tests.

## Buenas prácticas

- Gestiona cambios de esquema únicamente mediante Alembic.
- Registra nuevos modelos en `app/db/base_models.py` para que aparezcan en `autogenerate`.
- Mantén secrets fuera del repositorio y usa `.env` para desarrollo o un gestor de secretos en producción.

---

¿Quieres que añada una sección de ejemplo de despliegue Docker o que actualice `requirements.txt` para limpiar dependencias opcionales?