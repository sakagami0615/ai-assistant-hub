import os
import secrets
from collections.abc import Mapping
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "testserver"})
DEFAULT_ALLOWED_HOSTS = ("localhost", "127.0.0.1", "testserver")
INSECURE_SECRET_KEYS = frozenset({"development-only-secret-key"})
MIN_SECRET_KEY_LENGTH = 32


def _parse_bool(raw: str | None, *, default: bool = False) -> bool:
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def load_security_settings(
    env: Mapping[str, str],
) -> tuple[str, bool, list[str]]:
    debug = _parse_bool(env.get("DJANGO_DEBUG"), default=False)

    allowed_hosts = list(DEFAULT_ALLOWED_HOSTS)
    for raw_host in env.get("DJANGO_ALLOWED_HOSTS", "").split(","):
        host = raw_host.strip()
        if host and host not in allowed_hosts:
            allowed_hosts.append(host)

    is_local_only = all(host.lower() in LOCAL_HOSTS for host in allowed_hosts)

    if debug and not is_local_only:
        raise ImproperlyConfigured(
            "DJANGO_DEBUG cannot be enabled when non-local hosts are configured "
            "in DJANGO_ALLOWED_HOSTS."
        )

    raw_secret_key = env.get("DJANGO_SECRET_KEY", "").strip()
    if raw_secret_key:
        if raw_secret_key in INSECURE_SECRET_KEYS:
            raise ImproperlyConfigured(
                "DJANGO_SECRET_KEY must not use a known placeholder value."
            )
        if not is_local_only and (
            len(raw_secret_key) < MIN_SECRET_KEY_LENGTH
            or raw_secret_key.startswith("django-insecure-")
        ):
            raise ImproperlyConfigured(
                "DJANGO_SECRET_KEY must be at least 32 characters and not start "
                "with 'django-insecure-' when non-local hosts are configured."
            )
        secret_key = raw_secret_key
    elif is_local_only:
        secret_key = secrets.token_urlsafe(50)
    else:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must be set when non-local hosts are configured "
            "in DJANGO_ALLOWED_HOSTS."
        )

    return secret_key, debug, allowed_hosts


SECRET_KEY, DEBUG, ALLOWED_HOSTS = load_security_settings(os.environ)

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "todos.apps.TodosConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "todo_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "todo_project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(os.environ.get("SQLITE_PATH", BASE_DIR / "db.sqlite3")),
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "ja"
TIME_ZONE = "Asia/Tokyo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = Path(os.environ.get("STATIC_ROOT", "/tmp/todo-list-staticfiles"))
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
