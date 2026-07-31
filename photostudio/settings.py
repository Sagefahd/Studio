"""
Django settings for photostudio project.
"""
from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production-please')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='127.0.0.1,localhost', cast=Csv())

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    'accounts',
    'catalog',
    'orders',
    'payments',
    'announcements',
    'dashboard',
    'core',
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

ROOT_URLCONF = 'photostudio.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.site_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'photostudio.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
# For production (e.g. Postgres on Azure/Render), swap this for a DATABASE_URL-based config.

AUTH_USER_MODEL = 'accounts.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 6}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Accra'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'core:home'
LOGOUT_REDIRECT_URL = 'core:home'

# ---------------------------------------------------------------------------
# Site / business settings
# ---------------------------------------------------------------------------
SITE_NAME = config('SITE_NAME', default='Lens & Light Studios')
WHATSAPP_NUMBER = config('WHATSAPP_NUMBER', default='233200000000')  # international format, no +
DEPOSIT_PERCENTAGE = config('DEPOSIT_PERCENTAGE', default=50, cast=int)

# ---------------------------------------------------------------------------
# OTP / SMS settings
# ---------------------------------------------------------------------------
SMS_BACKEND = config('SMS_BACKEND', default='console')  # 'console' | 'arkesel'
ARKESEL_API_KEY = config('ARKESEL_API_KEY', default='')
ARKESEL_SENDER_ID = config('ARKESEL_SENDER_ID', default='PHOTOSTUDIO')
OTP_EXPIRY_MINUTES = config('OTP_EXPIRY_MINUTES', default=5, cast=int)
OTP_LENGTH = config('OTP_LENGTH', default=6, cast=int)

# ---------------------------------------------------------------------------
# MTN MoMo (Collections) API settings
# ---------------------------------------------------------------------------
MOMO_MODE = config('MOMO_MODE', default='mock')  # 'mock' | 'sandbox' | 'live'
MOMO_SUBSCRIPTION_KEY = config('MOMO_SUBSCRIPTION_KEY', default='')
MOMO_API_USER = config('MOMO_API_USER', default='')
MOMO_API_KEY = config('MOMO_API_KEY', default='')
MOMO_TARGET_ENVIRONMENT = config('MOMO_TARGET_ENVIRONMENT', default='sandbox')
MOMO_CALLBACK_HOST = config('MOMO_CALLBACK_HOST', default='http://localhost:8000')
MOMO_BASE_URL = config(
    'MOMO_BASE_URL',
    default='https://sandbox.momodeveloper.mtn.com' if MOMO_TARGET_ENVIRONMENT == 'sandbox'
    else 'https://proxy.momoapi.mtn.com'
)

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'
