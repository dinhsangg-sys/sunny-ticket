import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]
from config.secret import load_secret
SECRET_KEY = load_secret(BASE_DIR)
DEBUG = False
ALLOWED_HOSTS = [x.strip() for x in os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,172.16.150.157,sn.hoianmemorieslands.com,sunnygovn.com,www.sunnygovn.com').split(',') if x.strip()]
# Explicit deployment origin; also applies to development mode behind an HTTPS proxy.
CSRF_TRUSTED_ORIGINS = [x.strip() for x in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', 'https://sn.hoianmemorieslands.com,https://sunnygovn.com,https://www.sunnygovn.com').split(',') if x.strip()]
CSRF_FAILURE_VIEW = 'apps.legacy.errors.csrf_failure'
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','apps.accounts','apps.agencies','apps.audit','apps.legacy']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
MIDDLEWARE.append('apps.accounts.security.PrivateResponseMiddleware')
MIDDLEWARE.insert(4,'apps.accounts.security.LoginRateLimitMiddleware')
MIDDLEWARE.insert(1,'whitenoise.middleware.WhiteNoiseMiddleware')
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'config.wsgi.application'
DATABASES = {'default': {'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3','OPTIONS':{'timeout':20}}}
AUTH_USER_MODEL = 'accounts.User'
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.NumericPasswordValidator'}]
LANGUAGE_CODE = 'vi'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_TZ = True
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR/'staticfiles'
STATICFILES_DIRS = [BASE_DIR/'static']
MEDIA_ROOT = BASE_DIR/'media'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/login/'
DATA_UPLOAD_MAX_MEMORY_SIZE = 25 * 1024 * 1024
SESSION_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
LOGIN_ACCOUNT_LIMIT = int(os.environ.get('LOGIN_ACCOUNT_LIMIT','10'))
LOGIN_IP_LIMIT = int(os.environ.get('LOGIN_IP_LIMIT','200'))
COUNTER_PRIVATE_ROOT = Path(os.environ.get('COUNTER_PRIVATE_ROOT', BASE_DIR / 'private_counter'))
COUNTER_TICKET_FONT = os.environ.get('COUNTER_TICKET_FONT','')
COUNTER_EMAIL_ENABLED = os.environ.get('COUNTER_EMAIL_ENABLED','0') == '1'
EMAIL_HOST = os.environ.get('DJANGO_EMAIL_HOST','')
EMAIL_PORT = int(os.environ.get('DJANGO_EMAIL_PORT','587'))
EMAIL_HOST_USER = os.environ.get('DJANGO_EMAIL_HOST_USER','')
EMAIL_HOST_PASSWORD = os.environ.get('DJANGO_EMAIL_HOST_PASSWORD','')
EMAIL_USE_TLS = os.environ.get('DJANGO_EMAIL_USE_TLS','1') == '1'
EMAIL_USE_SSL = os.environ.get('DJANGO_EMAIL_USE_SSL','0') == '1'
EMAIL_TIMEOUT = 20
DEFAULT_FROM_EMAIL = os.environ.get('DJANGO_DEFAULT_FROM_EMAIL','')
SEPAY_ENABLED = os.environ.get('SEPAY_ENABLED','0') == '1'
SEPAY_MODE = os.environ.get('SEPAY_MODE','test')
SEPAY_WEBHOOK_SECRET = os.environ.get('SEPAY_WEBHOOK_SECRET','')
SEPAY_BANK_CODE = os.environ.get('SEPAY_BANK_CODE','')
SEPAY_GATEWAY = os.environ.get('SEPAY_GATEWAY','')
SEPAY_ACCOUNT_NUMBER = os.environ.get('SEPAY_ACCOUNT_NUMBER','')
SEPAY_ACCOUNT_NAME = os.environ.get('SEPAY_ACCOUNT_NAME','')
SEPAY_TTL_SECONDS = int(os.environ.get('SEPAY_TTL_SECONDS','900'))
SOUVENIRS_ENABLED = os.environ.get('SOUVENIRS_ENABLED','0') == '1'
SOUVENIRS_PUBLIC_ORIGIN = os.environ.get('SOUVENIRS_PUBLIC_ORIGIN','https://souvenirs.hoianmemorieslands.com')
INSTALLED_APPS += ['apps.souvenirs']
MIDDLEWARE.insert(1,'apps.souvenirs.routing.PublicHostMiddleware')
TEMPLATES[0]['OPTIONS']['context_processors'].append('apps.souvenirs.routing.context')
if SOUVENIRS_ENABLED:
    from urllib.parse import urlparse
    _souvenir_host=urlparse(SOUVENIRS_PUBLIC_ORIGIN).hostname
    if _souvenir_host and _souvenir_host not in ALLOWED_HOSTS:ALLOWED_HOSTS.append(_souvenir_host)

# QR opens the existing public catalog on the management domain.
SOUVENIRS_CATALOG_URL = os.environ.get('SOUVENIRS_CATALOG_URL','https://sn.hoianmemorieslands.com/souvenirs/catalog/')

# Public brand website and online sales. Existing internal host remains supported.
INSTALLED_APPS += ['apps.online']
PUBLIC_SITE_URL = os.environ.get('PUBLIC_SITE_URL','https://sunnygovn.com').rstrip('/')
PUBLIC_SITE_HOSTS = [v.strip().lower() for v in os.environ.get('PUBLIC_SITE_HOSTS','sunnygovn.com,www.sunnygovn.com').split(',') if v.strip()]
ONLINE_CHECKOUT_ENABLED = os.environ.get('ONLINE_CHECKOUT_ENABLED','0') == '1'
ONLINE_PAYMENT_OWNER = os.environ.get('ONLINE_PAYMENT_OWNER','')

HOI_AN_WEATHER_ENABLED = os.environ.get('HOI_AN_WEATHER_ENABLED','1') == '1'
HOI_AN_WEATHER_USER_AGENT = os.environ.get('HOI_AN_WEATHER_USER_AGENT','SunnyGovn/1.19.0 https://sunnygovn.com https://github.com/dinhsangg-sys/sunny-ticket')
CACHES = {
    'default': {'BACKEND':'django.core.cache.backends.locmem.LocMemCache'},
    'weather': {'BACKEND':'django.core.cache.backends.filebased.FileBasedCache','LOCATION':BASE_DIR/'weather_cache'},
}

ONLINE_ADMIN_EMAIL = os.environ.get('ONLINE_ADMIN_EMAIL','info@sunnygovn.com')
SUPPORT_EMAIL = os.environ.get('SUPPORT_EMAIL','info@sunnygovn.com')
BOOKING_SENDER_NAME = os.environ.get('BOOKING_SENDER_NAME','Booking Sunny Go')
SUPPORT_SENDER_NAME = os.environ.get('SUPPORT_SENDER_NAME','Info Sunnygo')
SUPPORT_IMAP_HOST = os.environ.get('SUPPORT_IMAP_HOST','')
SUPPORT_IMAP_PORT = int(os.environ.get('SUPPORT_IMAP_PORT','993'))
SUPPORT_IMAP_USER = os.environ.get('SUPPORT_IMAP_USER','info@sunnygovn.com')
SUPPORT_IMAP_PASSWORD = os.environ.get('SUPPORT_IMAP_PASSWORD','')
SUPPORT_IMAP_FOLDER = os.environ.get('SUPPORT_IMAP_FOLDER','INBOX')
SUPPORT_SMTP_HOST = os.environ.get('SUPPORT_SMTP_HOST','')
SUPPORT_SMTP_PORT = int(os.environ.get('SUPPORT_SMTP_PORT',str(EMAIL_PORT)))
SUPPORT_SMTP_USER = os.environ.get('SUPPORT_SMTP_USER','')
SUPPORT_SMTP_PASSWORD = os.environ.get('SUPPORT_SMTP_PASSWORD','')
SUPPORT_SMTP_USE_TLS = os.environ.get('SUPPORT_SMTP_USE_TLS','1' if EMAIL_USE_TLS else '0') == '1'
SUPPORT_SMTP_USE_SSL = os.environ.get('SUPPORT_SMTP_USE_SSL','1' if EMAIL_USE_SSL else '0') == '1'


# Local FAQ assistant only: no paid API, model or external chat dependency.
SUNNY_CHAT_ENABLED = os.environ.get('SUNNY_CHAT_ENABLED','1') == '1'
TEMPLATES[0]['OPTIONS']['context_processors'].append('apps.online.chat.context')

TEMPLATES[0]['OPTIONS']['context_processors'].append('apps.audit.views.context')
TEMPLATES[0]['OPTIONS']['context_processors'].append('apps.online.work_counts.context')
