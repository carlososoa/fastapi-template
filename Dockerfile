# ---------- Etapa 1: Builder ----------
FROM python:3.11-slim AS builder

WORKDIR /app

# Copiar requirements e instalar dependencias en un virtualenv
COPY requirements.txt .
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir -r requirements.txt


# ---------- Etapa 2: Runtime ----------
FROM python:3.11-slim

WORKDIR /app

# Dependencias mínimas del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    && rm -rf /var/lib/apt/lists/*

# Copiar el virtualenv desde la etapa builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copiar la aplicación
COPY app/ ./app/
COPY run.py .

# Copiar Alembic
COPY alembic/ ./alembic/
COPY alembic.ini .

# Copiar entrypoint
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# .env (opcional en contenedor, útil en desarrollo)
COPY .env .

# Crear usuario no-root
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Puerto de la app
EXPOSE 8002

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8002//v1/infra/health')" || exit 1

# Ejecutar migraciones y arrancar app
CMD ["./entrypoint.sh"]
