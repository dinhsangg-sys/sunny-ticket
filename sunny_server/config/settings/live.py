"""HTTPS deployment using the existing SQLite database and media paths."""
from .base import *
from config.secret import require_strong_key
require_strong_key(SECRET_KEY)
DEBUG=False
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=3600
SECURE_HSTS_INCLUDE_SUBDOMAINS=False
SECURE_HSTS_PRELOAD=False
if os.environ.get('DJANGO_TRUST_PROXY_HEADERS','0')=='1':
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
