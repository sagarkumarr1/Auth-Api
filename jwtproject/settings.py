from pathlib import Path
from datetime import timedelta
import os
from dotenv import load_dotenv

# .env file load 
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------
# SECURITY — very important
# ---------------------------------------------------------------
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY .env mein set karo!")

DEBUG = os.environ.get('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# ---------------------------------------------------------------
# APPS
# ---------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'axes',
    'corsheaders',

    # Internal
    'jwtapp',
]

AUTH_USER_MODEL = 'jwtapp.User'

# ---------------------------------------------------------------
# MIDDLEWARE
# ---------------------------------------------------------------
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',          # CORS — CommonMiddleware se pehle
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'axes.middleware.AxesMiddleware',                 # Brute-force protection
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'jwtproject.urls'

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

WSGI_APPLICATION = 'jwtproject.wsgi.application'

# ---------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        # Production mein PostgreSQL use karo:
        # 'ENGINE': 'django.db.backends.postgresql',
        # 'NAME':     os.environ.get('DB_NAME'),
        # 'USER':     os.environ.get('DB_USER'),
        # 'PASSWORD': os.environ.get('DB_PASSWORD'),
        # 'HOST':     os.environ.get('DB_HOST', 'localhost'),
        # 'PORT':     os.environ.get('DB_PORT', '5432'),
    }
}

# ---------------------------------------------------------------
# PASSWORD VALIDATORS
# ---------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ---------------------------------------------------------------
# INTERNATIONALISATION
# ---------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE     = 'Asia/Kolkata'
USE_I18N      = True
USE_TZ        = True
STATIC_URL    = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------------------------------------------------------
# AUTHENTICATION BACKENDS
# ---------------------------------------------------------------
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',       # Brute-force tracking
    'jwtapp.backends.EmailOrMobileBackend',      # Email ya Mobile se login
    'django.contrib.auth.backends.ModelBackend', # Default Django admin
]

# ---------------------------------------------------------------
# REST FRAMEWORK
# ---------------------------------------------------------------
REST_FRAMEWORK = {
    'EXCEPTION_HANDLER': 'jwtapp.utils.custom_exception_handler',
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '20/minute',
        'user': '200/minute',
    },
}

# ---------------------------------------------------------------
# JWT SETTINGS
# ---------------------------------------------------------------
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS':  True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'UPDATE_LAST_LOGIN': True,
}

# ---------------------------------------------------------------
# AXES — Brute Force Protection
# ---------------------------------------------------------------
AXES_FAILURE_LIMIT      = 5        # 5 galat attempts
AXES_COOLOFF_TIME       = 1        # 1 ghante ke liye lock
AXES_RESET_ON_SUCCESS   = True
AXES_LOCKOUT_PARAMETERS = ['username', 'ip_address']

# ---------------------------------------------------------------
# CORS
# ---------------------------------------------------------------
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True
else:
    # Production mein sirf apna domain
    CORS_ALLOWED_ORIGINS = os.environ.get(
        'CORS_ALLOWED_ORIGINS', 'http://localhost:3000'
    ).split(',')

# ---------------------------------------------------------------
# EMAIL
# ---------------------------------------------------------------
EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.gmail.com'
EMAIL_USE_TLS       = True
EMAIL_PORT          = 587
EMAIL_HOST_USER     = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')

# ---------------------------------------------------------------
# GOOGLE OAUTH2
# ---------------------------------------------------------------
GOOGLE_OAUTH2_CLIENT_ID = os.environ.get('GOOGLE_OAUTH2_CLIENT_ID', '')

# ---------------------------------------------------------------
# SWAGGER (drf-spectacular)
# ---------------------------------------------------------------
SPECTACULAR_SETTINGS = {
    'TITLE':       'E-Commerce JWT Auth API',
    'DESCRIPTION': 'Customer, Vendor, Admin roles — JWT auth system',
    'VERSION':     '1.0.0',
}
