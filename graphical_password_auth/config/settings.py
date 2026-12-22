"""
Django settings for the Graphical Password Authentication System.

Secrets (SECRET_KEY, GRAPHICAL_PASSWORD_ENCRYPTION_KEY, SMTP password) are read
from environment variables. During development they are loaded from a local
`.env` file (see `.env.example`). The `.env` file must never be committed to Git.
"""

import os
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load variables from .env (if present) into os.environ.
load_dotenv(BASE_DIR / ".env")

RUNNING_TESTS = len(sys.argv) > 1 and sys.argv[1] == "test"


def env_bool(name, default=False):
    """Read a true/false value from the environment."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    """Read a comma-separated list from the environment."""
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


# ---------------------------------------------------------------------------
# Core security settings
# ---------------------------------------------------------------------------
DEBUG = env_bool("DJANGO_DEBUG", default=True)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG or RUNNING_TESTS:
        # Development-only fallback so a fresh checkout starts. Never used in production.
        SECRET_KEY = "dev-only-insecure-secret-key-change-me"
    else:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DEBUG is False.")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost,testserver")

# Fernet key used ONLY for graphical credentials. It is deliberately separate
# from SECRET_KEY. Losing this key means every user must re-enroll.
GRAPHICAL_PASSWORD_ENCRYPTION_KEY = os.environ.get("GRAPHICAL_PASSWORD_ENCRYPTION_KEY", "")
if not GRAPHICAL_PASSWORD_ENCRYPTION_KEY and RUNNING_TESTS:
    from cryptography.fernet import Fernet

    # Automated tests use a throw-away key generated for this run.
    GRAPHICAL_PASSWORD_ENCRYPTION_KEY = Fernet.generate_key().decode()

# ---------------------------------------------------------------------------
# Graphical password configuration
# ---------------------------------------------------------------------------
GRAPHICAL_PASSWORD = {
    # Number of click points that make up a graphical password.
    "CLICK_POINTS": int(os.environ.get("GP_CLICK_POINTS", 5)),
    # Tolerance radius as a percentage of the image diagonal.
    # 5 means a click is accepted if it is within 5% of the diagonal length
    # from the enrolled point (about 48 px on a 800 x 533 image).
    "TOLERANCE_PERCENT": float(os.environ.get("GP_TOLERANCE_PERCENT", 5)),
    # Account lockout policy.
    "MAX_FAILED_ATTEMPTS": int(os.environ.get("GP_MAX_FAILED_ATTEMPTS", 5)),
    "LOCKOUT_MINUTES": int(os.environ.get("GP_LOCKOUT_MINUTES", 5)),
    # Request throttling: max verification requests per client IP per window.
    "THROTTLE_MAX_REQUESTS": int(os.environ.get("GP_THROTTLE_MAX_REQUESTS", 20)),
    "THROTTLE_WINDOW_SECONDS": int(os.environ.get("GP_THROTTLE_WINDOW_SECONDS", 60)),
    # A login challenge (image shown to the user) expires after this many seconds.
    "LOGIN_CHALLENGE_SECONDS": int(os.environ.get("GP_LOGIN_CHALLENGE_SECONDS", 300)),
    # How long a "confirm your recovery password" step stays valid when changing credentials.
    "CHANGE_CONFIRMATION_SECONDS": 600,
}

# Image upload rules for authentication images.
AUTH_IMAGE_MAX_UPLOAD_MB = 5
AUTH_IMAGE_ALLOWED_FORMATS = ("JPEG", "PNG", "WEBP")
AUTH_IMAGE_MIN_WIDTH = 400
AUTH_IMAGE_MIN_HEIGHT = 300

# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    # Project applications
    "core",
    "accounts",
    "gallery",
    "authentication",
    "security",
    "dashboard",
    "awareness",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Database (SQLite)
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / os.environ.get("SQLITE_DB_NAME", "db.sqlite3"),
        "OPTIONS": {
            # Wait up to 20 s for a write lock instead of failing immediately.
            "timeout": 20,
            # Every transaction.atomic() block takes SQLite's write lock at the
            # start, so two simultaneous login requests for the same account are
            # processed one after the other and cannot bypass the lockout counter.
            "transaction_mode": "IMMEDIATE",
        },
        # Tests use a temporary file database (not in-memory) so that the
        # concurrency test behaves like the real application.
        "TEST": {"NAME": BASE_DIR / "test_db.sqlite3"},
    }
}

# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "authentication:login"
LOGIN_REDIRECT_URL = "dashboard:home"
LOGOUT_REDIRECT_URL = "core:home"

# Recovery / e-mail verification links expire after 30 minutes.
PASSWORD_RESET_TIMEOUT = 30 * 60

# ---------------------------------------------------------------------------
# Sessions and cookies
# ---------------------------------------------------------------------------
SESSION_COOKIE_AGE = 60 * 60  # 1 hour
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

if not DEBUG:
    # Production hardening (requires HTTPS in front of Django).
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", 3600))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# ---------------------------------------------------------------------------
# Cache (used for request throttling). Local memory – no Redis needed.
# ---------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "graphical-password-cache",
    }
}

# ---------------------------------------------------------------------------
# E-mail. Development prints e-mails to the terminal (console backend).
# Set EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend and the SMTP
# variables in .env to send real e-mails.
# ---------------------------------------------------------------------------
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "GraphiPass <no-reply@graphipass.local>")

# ---------------------------------------------------------------------------
# Internationalisation
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = os.environ.get("DJANGO_TIME_ZONE", "Asia/Kolkata")
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static and media files
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Reject request bodies larger than 6 MB (image uploads are limited to 5 MB).
DATA_UPLOAD_MAX_MEMORY_SIZE = 6 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 6 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Logging. Graphical coordinates are NEVER logged anywhere.
# ---------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "simple"}},
    "loggers": {
        "graphipass": {"handlers": ["console"], "level": "INFO" if not RUNNING_TESTS else "CRITICAL"},
    },
}
