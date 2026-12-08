"""
Django settings for the dynamic portfolio project.

Local development defaults. For a public deployment set the environment variables
DJANGO_SECRET_KEY, DJANGO_DEBUG=0 and DJANGO_ALLOWED_HOSTS.
"""

import os
from pathlib import Path

import dj_database_url

from django.templatetags.static import static
from django.urls import reverse_lazy

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-local-only-p6+5wq+wp(7-qfea9-n!q@#96*&w)%9-0%fxv9+4dw9",
)
# Debug is on by default locally, but off by default on Render (which sets RENDER=true),
# so the public site never shows Django's error pages with code and settings.
DEBUG = os.environ.get("DJANGO_DEBUG", "0" if os.environ.get("RENDER") else "1") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
CSRF_TRUSTED_ORIGINS = []

# Render sets this automatically to the service's public hostname (e.g. myapp.onrender.com).
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")

INSTALLED_APPS = [
    # Unfold (modern admin theme) must come before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "portfolio.apps.PortfolioConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # Serves collected static files in production (Render has no separate web server for them).
    "whitenoise.middleware.WhiteNoiseMiddleware",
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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Uses DATABASE_URL when set (e.g. a PostgreSQL database on Render or Neon), so data
# survives redeploys; otherwise the local SQLite file.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        conn_health_checks=True,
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

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG
        else "django.contrib.staticfiles.storage.StaticFilesStorage"
    },
}

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "admin:login"
LOGIN_REDIRECT_URL = "admin:index"

# Contact-form messages are saved in the database and shown in the admin.
# Emails are printed to the console in local development.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ---------------------------------------------------------------------------
# Admin theme (django-unfold)
# ---------------------------------------------------------------------------
UNFOLD = {
    "SITE_TITLE": "Portfolio Studio",
    "SITE_HEADER": "Portfolio Studio",
    "SITE_SUBHEADER": "Manage every portfolio",
    "SITE_SYMBOL": "rocket_launch",
    "SITE_URL": "/",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "SHOW_BACK_BUTTON": True,
    "DASHBOARD_CALLBACK": "portfolio.dashboard.dashboard_callback",
    "STYLES": [lambda request: static("portfolio/css/admin-extra.css")],
    "COLORS": {
        "primary": {
            "50": "oklch(97.7% .014 275)",
            "100": "oklch(94.6% .033 275)",
            "200": "oklch(90.2% .063 275)",
            "300": "oklch(82.7% .119 275)",
            "400": "oklch(71.4% .18 275)",
            "500": "oklch(62.7% .22 275)",
            "600": "oklch(55.8% .24 275)",
            "700": "oklch(49.6% .22 275)",
            "800": "oklch(43.8% .19 275)",
            "900": "oklch(38.1% .16 275)",
            "950": "oklch(29.1% .13 275)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Overview",
                "items": [
                    {"title": "Dashboard", "icon": "space_dashboard", "link": reverse_lazy("admin:index")},
                    {"title": "View my portfolio", "icon": "open_in_new", "link": reverse_lazy("portfolio:mine")},
                ],
            },
            {
                "title": "Portfolio content",
                "separator": True,
                "items": [
                    {"title": "Profiles (all sections)", "icon": "badge",
                     "link": reverse_lazy("admin:portfolio_profile_changelist")},
                    {"title": "Projects", "icon": "rocket",
                     "link": reverse_lazy("admin:portfolio_project_changelist")},
                    {"title": "Skills", "icon": "bolt", "link": reverse_lazy("admin:portfolio_skill_changelist")},
                    {"title": "Experience", "icon": "work_history",
                     "link": reverse_lazy("admin:portfolio_experience_changelist")},
                    {"title": "Education", "icon": "school",
                     "link": reverse_lazy("admin:portfolio_education_changelist")},
                    {"title": "Services", "icon": "design_services",
                     "link": reverse_lazy("admin:portfolio_service_changelist")},
                    {"title": "Testimonials", "icon": "format_quote",
                     "link": reverse_lazy("admin:portfolio_testimonial_changelist")},
                    {"title": "Certifications", "icon": "workspace_premium",
                     "link": reverse_lazy("admin:portfolio_certification_changelist")},
                    {"title": "Achievements", "icon": "emoji_events",
                     "link": reverse_lazy("admin:portfolio_achievement_changelist")},
                    {"title": "Social links", "icon": "share",
                     "link": reverse_lazy("admin:portfolio_sociallink_changelist")},
                ],
            },
            {
                "title": "Inbox",
                "separator": True,
                "items": [
                    {"title": "Contact messages", "icon": "mail",
                     "link": reverse_lazy("admin:portfolio_contactmessage_changelist"),
                     "badge": "portfolio.dashboard.unread_badge"},
                ],
            },
            {
                "title": "Administration",
                "separator": True,
                "items": [
                    {"title": "Users", "icon": "group", "link": reverse_lazy("admin:auth_user_changelist"),
                     "permission": "portfolio.dashboard.is_superuser"},
                    {"title": "Roles (groups)", "icon": "admin_panel_settings",
                     "link": reverse_lazy("admin:auth_group_changelist"),
                     "permission": "portfolio.dashboard.is_superuser"},
                    {"title": "Site settings", "icon": "settings",
                     "link": reverse_lazy("admin:portfolio_sitesettings_changelist"),
                     "permission": "portfolio.dashboard.is_superuser"},
                ],
            },
        ],
    },
}
