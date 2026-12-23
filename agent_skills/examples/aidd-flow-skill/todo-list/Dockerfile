FROM python:3.14.11-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0

COPY --from=ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f /uv /uvx /bin/

RUN DEBIAN_FRONTEND=noninteractive apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y --no-install-recommends \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ca-certificates \
    && update-ca-certificates \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_CACHE_DIR=/tmp/uv-cache \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --dev \
    && rm -rf /tmp/uv-cache

ENV UV_NO_SYNC=1 \
    RUFF_CACHE_DIR=/tmp/ruff-cache

RUN groupadd --system app \
    && useradd --system --gid app --create-home app \
    && mkdir -p /data /tmp/todo-list-staticfiles /tmp/uv-cache /tmp/ruff-cache \
    && chown -R app:app /data /tmp/todo-list-staticfiles /tmp/uv-cache /tmp/ruff-cache

COPY --chown=app:app . .

USER app

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && exec gunicorn todo_project.wsgi:application --bind 0.0.0.0:8000 --workers 1 --threads 4"]
