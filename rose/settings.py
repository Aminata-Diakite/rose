"""
Réglages de Rose (prototype DigiFemmes).
Les secrets sont lus dans le fichier .env (jamais partagé, jamais sur GitHub).
"""
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env(*noms, defaut=""):
    """Lit la première variable trouvée dans .env (plusieurs noms acceptés)."""
    for nom in noms:
        valeur = os.getenv(nom)
        if valeur:
            return valeur.strip()
    return defaut


DEBUG = env("DEBUG", "DJANGO_DEBUG", defaut="True").lower() in ("1", "true", "oui", "yes")

SECRET_KEY = env("SECRET_KEY", "DJANGO_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY manque dans le fichier .env")

ALLOWED_HOSTS = [h.strip() for h in env("ALLOWED_HOSTS", defaut="127.0.0.1,localhost").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "axes",
    "accounts",   # connexion anonyme, Quitter, Tout effacer
    "coffre",     # données chiffrées (liens, dossiers, veille, alertes)
    "signaler",   # 5 à 8
    "supprimer",  # 9 et 10
    "suivi",      # 11 et 12
    "veille",     # 13 à 16
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "csp.middleware.CSPMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "rose.middleware.PasDeCacheMiddleware",
    "axes.middleware.AxesMiddleware",  # doit rester le dernier
]

ROOT_URLCONF = "rose.urls"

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
                "rose.context_processors.rose",
            ],
        },
    },
]

WSGI_APPLICATION = "rose.wsgi.application"

# SQLite pour la démo. PostgreSQL = feuille de route (voir GUIDE).
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]
LOGIN_URL = "connexion"

# Session : 15 minutes sans rien faire = déconnexion.
SESSION_COOKIE_AGE = 15 * 60
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SAMESITE = "Strict"

# 5 essais ratés = pseudo bloqué 15 minutes. Aucune adresse IP gardée.
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCKOUT_PARAMETERS = ["username"]
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = "accounts/bloque.html"
AXES_USERNAME_FORM_FIELD = "pseudo"
AXES_PASSWORD_FORM_FIELD = "code"
AXES_DISABLE_ACCESS_LOG = True
AXES_ENABLE_ACCESS_FAILURE_LOG = False
AXES_CLIENT_IP_CALLABLE = "rose.securite.ip_anonyme"
SILENCED_SYSTEM_CHECKS = ["axes.W006"]

# En-têtes de sécurité
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"  # aucune adresse de Rose envoyée aux autres sites
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "default-src": ["'self'"],
        "script-src": ["'self'"],
        "style-src": ["'self'"],
        "img-src": ["'self'", "data:"],
        "font-src": ["'self'"],
        "connect-src": ["'self'"],
        "object-src": ["'none'"],
        "base-uri": ["'none'"],
        "frame-ancestors": ["'none'"],
        "form-action": ["'self'"],
    }
}
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Journaux : seulement les erreurs, jamais de donnée personnelle.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
        "rose": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Abidjan"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# E-mail : en démo, les e-mails s'affichent dans le terminal (pas envoyés).
MAILERS = {
    "default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"},
}
DEFAULT_FROM_EMAIL = env("EMAIL_EXPEDITEUR", defaut="rose@localhost")

# --- Réglages propres à Rose ----------------------------------------------
ROSE_CLE_CHIFFREMENT = env("ENCRYPTION_KEY", "ROSE_CLE_CHIFFREMENT", "FERNET_KEY").removeprefix("b'").strip("'\"")
ROSE_SITE_NEUTRE = env("SITE_NEUTRE", defaut="https://www.google.com/search?q=m%C3%A9t%C3%A9o+abidjan")
ROSE_JOURS_INACTIVITE = int(env("JOURS_INACTIVITE", defaut="30"))  # effacement auto
ROSE_HEURE_VEILLE = env("HEURE_VEILLE", defaut="20 h")

GEMINI_API_KEY = env("GEMINI_API_KEY")
GEMINI_MODELE = env("GEMINI_MODELE", defaut="gemini-flash-latest")

# Recherche web pour la veille : "brave" ou "serper" (offres gratuites limitées).
SEARCH_PROVIDER = env("SEARCH_PROVIDER", defaut="brave").lower()
SEARCH_API_KEY = env("SEARCH_API_KEY")
