FROM python:3.14

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_CACHE_DIR=/tmp/uv-cache \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --dev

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
