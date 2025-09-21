FROM python:3.12.3-slim

RUN apt-get update && apt-get install -y \
    curl \
    python3-dev \
    libpq-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry==2.1.4

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VENV_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

COPY admin/pyproject.toml admin/poetry.lock* ./
RUN poetry install --no-root && rm -rf $POETRY_CACHE_DIR

# Crear un usuario con el mismo UID y GID que el usuario host (Se debe configurar en el .env)
# Soluciona problemas de permisos de archivos cuando el contenedor crea un archivo desde el código.
ARG UID=1000
ARG GID=1000

RUN if [ ${UID:-0} -ne 0 ] && [ ${GID:-0} -ne 0 ]; then \
        groupadd -g ${GID} appuser && \
        useradd -u ${UID} -g ${GID} -d /home/appuser -m -s /bin/bash appuser && \
        chown -R ${UID}:${GID} /app /home/appuser; \
    else \
        adduser --disabled-password --gecos '' appuser; \
    fi

USER appuser

ENV FLASK_APP=main.py
ENV FLASK_ENV=development
ENV PYTHONPATH=/app

CMD ["flask", "run"]