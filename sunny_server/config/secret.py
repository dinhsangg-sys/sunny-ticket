"""Never reuse a publicly known development signing key."""
import os,secrets
from django.core.exceptions import ImproperlyConfigured

def load_secret(base):
    value=os.environ.get('DJANGO_SECRET_KEY','')
    if value:return value
    if os.environ.get('DJANGO_SETTINGS_MODULE','').endswith(('.live','.production')):
        raise ImproperlyConfigured('Set a private DJANGO_SECRET_KEY before running live settings.')
    path=base/'.local-secret-key'
    try:
        descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:
        value=path.read_text(encoding='ascii').strip()
    else:
        value=secrets.token_urlsafe(64)
        with os.fdopen(descriptor,'w',encoding='ascii') as file:file.write(value)
    if len(value)<50:raise ImproperlyConfigured('Invalid local signing key. Set DJANGO_SECRET_KEY.')
    return value

def require_strong_key(value):
    if len(value)<50 or len(set(value))<5 or value.startswith('django-insecure-'):
        raise ImproperlyConfigured('DJANGO_SECRET_KEY must be a strong private random key.')
