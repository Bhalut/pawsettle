from __future__ import annotations

import importlib.util
import os
import sys
from datetime import timedelta
from pathlib import Path

import dj_database_url
from corsheaders.defaults import default_headers
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DEBUG", "0") == "1"
TESTING = "test" in sys.argv
TIME_ZONE = os.environ.get("TIME_ZONE", "UTC")

SECRET_KEY = os.environ.get("SECRET_KEY", "")
if not SECRET_KEY and not (DEBUG or TESTING):
    raise ImproperlyConfigured("SECRET_KEY environment variable is required when DEBUG is off.")
if not SECRET_KEY:
    SECRET_KEY = "pawsettle-insecure-dev-key-do-not-use-in-production"


def _split_csv(name: str, default: str = "") -> list[str]:
    value = os.environ.get(name, default)
    return [item.strip() for item in value.split(",") if item.strip()]


ALLOWED_HOSTS = _split_csv("ALLOWED_HOSTS", "*" if DEBUG else "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = _split_csv("CSRF_TRUSTED_ORIGINS")

# ── Apps ────────────────────────────────────────────────────────

_INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "apps.users",
    "apps.pets",
    "apps.claims",
]

if importlib.util.find_spec("drf_spectacular") is not None:
    _INSTALLED_APPS.append("drf_spectacular")

INSTALLED_APPS = tuple(_INSTALLED_APPS)

# ── Middleware (order matters) ──────────────────────────────────

MIDDLEWARE = (
    "django.middleware.security.SecurityMiddleware",
    "core.middleware.RequestIdMiddleware",
    "core.middleware.RequestLoggingMiddleware",
    "core.middleware.SecurityHeadersMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.GlobalExceptionMiddleware",
)

ROOT_URLCONF = "core.urls"

TEMPLATES = (
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": (
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ),
        },
    },
)

WSGI_APPLICATION = "core.wsgi.application"
ASGI_APPLICATION = "core.asgi.application"

# ── Database ────────────────────────────────────────────────────

DATABASE_URL = os.environ.get("DATABASE_URL")
ALLOW_SQLITE_FALLBACK = os.environ.get("ALLOW_SQLITE_FALLBACK", "0") == "1"

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=int(os.environ.get("DATABASE_CONN_MAX_AGE", "600")),
        ),
    }
elif TESTING or ALLOW_SQLITE_FALLBACK:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:" if TESTING else BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured(
        "DATABASE_URL is required. PostgreSQL is the canonical runtime. "
        "Set ALLOW_SQLITE_FALLBACK=1 only for local convenience or test execution."
    )

AUTH_PASSWORD_VALIDATORS = (
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
)

# ── i18n / Static / Media ──────────────────────────────────────

LANGUAGE_CODE = "en-us"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ── Auth ────────────────────────────────────────────────────────

AUTH_USER_MODEL = "users.User"

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

# ── DRF ─────────────────────────────────────────────────────────

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("core.api.cookie_auth_backend.CookieJWTAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_THROTTLE_CLASSES": (
        "core.api.throttling.AnonBurstRateThrottle",
        "core.api.throttling.BurstRateThrottle",
        "core.api.throttling.SustainedRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "anon_burst": "5/minute",
        "burst": "60/minute",
        "sustained": "1000/day",
    },
    "DEFAULT_PAGINATION_CLASS": "core.api.pagination.DefaultPageNumberPagination",
    "EXCEPTION_HANDLER": "core.api.exception_handler.custom_exception_handler",
}

if importlib.util.find_spec("drf_spectacular") is not None:
    REST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = "drf_spectacular.openapi.AutoSchema"

if TESTING:
    REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = ()

# ── Celery ──────────────────────────────────────────────────────

CELERY_BROKER_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = CELERY_BROKER_URL
CELERY_ACCEPT_CONTENT = ("json",)
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ALWAYS_EAGER = TESTING or os.environ.get("CELERY_TASK_ALWAYS_EAGER", "0") == "1"

# ── OpenAPI ─────────────────────────────────────────────────────

SPECTACULAR_SETTINGS = {
    "TITLE": "Pawsettle API",
    "DESCRIPTION": "Pet insurance reimbursement platform API.",
    "VERSION": "1.0.0",
}

# ── CORS ────────────────────────────────────────────────────────

CORS_ALLOW_HEADERS = list(default_headers) + [
    "idempotency-key",
]

CORS_ALLOW_ALL_ORIGINS = DEBUG and not _split_csv("CORS_ALLOWED_ORIGINS")
CORS_ALLOWED_ORIGINS = _split_csv("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True

# ── Misc ────────────────────────────────────────────────────────

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
TEST_RUNNER = "core.test_runner.PawsettleDiscoverRunner"

# ── Logging ─────────────────────────────────────────────────────

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "request_id": {"()": "core.logging_filters.RequestIdFilter"},
    },
    "formatters": {
        "standard": {
            "format": "%(asctime)s %(levelname)s %(name)s request_id=%(request_id)s %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "filters": ("request_id",),
        },
    },
    "root": {
        "handlers": ("console",),
        "level": "WARNING" if TESTING else os.environ.get("LOG_LEVEL", "INFO"),
    },
}
