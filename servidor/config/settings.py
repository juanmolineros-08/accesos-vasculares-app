"""
Configuración del servidor de Accesos Vasculares (Django 6.1.2 + DRF).

Los datos sensibles (clave secreta, modo depuración, hosts permitidos) se leen
de variables de entorno para NO dejarlos escritos en el código ni subirlos a
GitHub. Si no existen, se usan valores de desarrollo seguros para correr local.
"""
import os
from pathlib import Path

# Carpeta raíz del proyecto (donde está manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# --- Seguridad ---------------------------------------------------------------
# La clave secreta se toma de la variable de entorno DJANGO_SECRET_KEY.
# El valor por defecto solo sirve para desarrollo local.
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'dev-inseguro-cambiar-en-produccion-x1y2z3',
)

# DEBUG=True muestra errores detallados. En producción debe ser False.
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# Hosts desde los que se acepta la conexión. Con ngrok cambia la URL, por eso
# se permite configurarlos por variable de entorno; '*' acepta cualquiera.
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '*').split(',')

# Orígenes de confianza para peticiones POST a través de HTTPS (ngrok).
CSRF_TRUSTED_ORIGINS = [
    o for o in os.environ.get(
        'DJANGO_CSRF_TRUSTED_ORIGINS',
        'https://*.ngrok-free.dev,https://*.ngrok-free.app,https://*.ngrok.io',
    ).split(',') if o
]

# --- Aplicaciones ------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',   # Django REST Framework: construye la API JSON.
    'core',             # Nuestra app con la lógica de accesos y alertas.
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# --- Base de datos -----------------------------------------------------------
# SQLite: un solo archivo (db.sqlite3). Suficiente para el prototipo.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# --- Validación de contraseñas ----------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.'
             'UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.'
             'MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.'
             'CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.'
             'NumericPasswordValidator'},
]

# --- Internacionalización ----------------------------------------------------
LANGUAGE_CODE = 'es-co'
TIME_ZONE = 'America/Bogota'
USE_I18N = True
USE_TZ = True

# --- Archivos estáticos ------------------------------------------------------
STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# --- Django REST Framework ---------------------------------------------------
REST_FRAMEWORK = {
    # Por ahora la API es abierta (el prototipo no usa autenticación de token).
    # Cuando se agregue seguridad, aquí se cambia a IsAuthenticated + JWT.
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
}
