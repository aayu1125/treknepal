"""Django settings for TrekNepal.

Secrets and environment-specific values come from environment variables
(see .env.example). Nothing secret is stored in this file.
"""
import os
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# --- Core -------------------------------------------------------------------
SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.environ.get("DEBUG", "False") == "True"
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [
    f"https://{h}" for h in ALLOWED_HOSTS if h not in ("localhost", "127.0.0.1")
]

CLOUDINARY_URL = os.environ.get("CLOUDINARY_URL", "")

INSTALLED_APPS = [
    "jazzmin",  # admin theme (must come before django.contrib.admin)
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "django_filters",
    "drf_yasg",  # Swagger docs
    "django_ckeditor_5",  # rich text editor for blog posts
    "corsheaders",
    "treks",
    "blog",
    "pages",
]
if CLOUDINARY_URL:
    INSTALLED_APPS += ["cloudinary_storage", "cloudinary"]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if not DEBUG:
    # WhiteNoise serves collected static files in production; runserver handles them locally.
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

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
            ],
        },
    },
]

# --- Database: SQLite on the laptop, PostgreSQL in production ----------------
# An empty DATABASE_URL (as in .env.example) falls back to SQLite.
DATABASES = {
    "default": dj_database_url.parse(
        os.environ.get("DATABASE_URL") or f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Do not crash collectstatic on a missing file referenced inside third-party CSS.
WHITENOISE_MANIFEST_STRICT = False

# --- Static and media files --------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    # Uploaded images: Cloudinary in production (Render's disk is wiped on deploy)
    "default": {
        "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"
        if CLOUDINARY_URL
        else "django.core.files.storage.FileSystemStorage"
    },
    # Static files: WhiteNoise with hashed names in production
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# --- Django REST Framework ---------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 9,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.environ.get("ANON_THROTTLE_RATE", "100/hour"),
        "user": os.environ.get("USER_THROTTLE_RATE", "1000/hour"),
    },
}

# Login tokens last 8 hours so visitors are not logged out while browsing.
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(hours=8)}

# --- Swagger docs (drf-yasg) at /swagger/ ---------------------------------------
SWAGGER_SETTINGS = {
    "USE_SESSION_AUTH": True,
    "LOGIN_URL": "rest_framework:login",
    "LOGOUT_URL": "rest_framework:logout",
    # "Authorize" button: paste  Bearer <access token>
    "SECURITY_DEFINITIONS": {
        "Bearer": {"type": "apiKey", "name": "Authorization", "in": "header"},
    },
}

# --- Rich text editor (CKEditor 5) for blog post content -------------------------
CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"  # only staff can upload images
CKEDITOR_5_CONFIGS = {
    "default": {
        "toolbar": {
            "items": [
                "heading", "|", "bold", "italic", "link",
                "bulletedList", "numberedList", "blockQuote", "imageUpload",
            ],
        },
    },
    "extends": {
        "toolbar": {
            "items": [
                "heading", "|", "bold", "italic", "underline", "strikethrough",
                "link", "|", "bulletedList", "numberedList", "todoList", "|",
                "blockQuote", "codeBlock", "insertTable", "imageUpload", "|",
                "undo", "redo",
            ],
            "shouldNotGroupWhenFull": True,
        },
        "heading": {
            "options": [
                {"model": "paragraph", "title": "Paragraph", "class": "ck-heading_paragraph"},
                {"model": "heading2", "view": "h2", "title": "Heading 1", "class": "ck-heading_heading2"},
                {"model": "heading3", "view": "h3", "title": "Heading 2", "class": "ck-heading_heading3"},
            ]
        },
    },
}

# --- Jazzmin admin theme ---------------------------------------------------------
JAZZMIN_SETTINGS = {
    "site_title": "TrekNepal Admin",
    "site_header": "TrekNepal",
    "site_brand": "TrekNepal",
    "welcome_sign": "Welcome to the TrekNepal admin",
    "copyright": "TrekNepal",
    "search_model": ["treks.Trek", "blog.Post"],
    "topmenu_links": [
        {"name": "View site", "url": "/", "new_window": True},
        {"name": "API docs", "url": "/swagger/", "new_window": True},
    ],
    "icons": {
        "auth.User": "fas fa-user",
        "auth.Group": "fas fa-users",
        "treks.Trek": "fas fa-mountain",
        "treks.Review": "fas fa-star",
        "blog.Category": "fas fa-tags",
        "blog.Post": "fas fa-newspaper",
        "blog.Comment": "fas fa-comments",
    },
    "related_modal_active": True,
}
JAZZMIN_UI_TWEAKS = {"theme": "flatly", "navbar": "navbar-dark", "sidebar": "sidebar-dark-primary"}

# CORS is only needed if the frontend is served from another origin.
CORS_ALLOWED_ORIGINS = [
    o.strip() for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()
]

# YouTube videos need the site address in the Referer header. Django hides it by default.
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

# --- Production security (applied when DEBUG=False) ---------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
