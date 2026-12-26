import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.getenv("DJANGO_DEBUG")=="1"
SECRET_KEY=os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS=os.getenv("DJANGO_ALLOWED_HOSTS","localhost,127.0.0.1").split(",")
INSTALLED_APPS=["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","commerce"]
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF="config.urls"
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages","commerce.seo.seo_context"]}}]
WSGI_APPLICATION="config.wsgi.application"
DATABASES={"default":{"ENGINE":"django.db.backends.postgresql","NAME":os.getenv("POSTGRES_DB","arghavan"),"USER":os.getenv("POSTGRES_USER","arghavan"),"PASSWORD":os.getenv("POSTGRES_PASSWORD",""),"HOST":os.getenv("POSTGRES_HOST","db"),"PORT":"5432"}} if os.getenv("POSTGRES_HOST") else {"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"dev.sqlite3"}}
LANGUAGE_CODE="fa"
TIME_ZONE="Asia/Tehran"
USE_TZ=True
STATIC_URL="/static/"
STATIC_ROOT=BASE_DIR/"staticfiles"
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_SSL_REDIRECT=not DEBUG
SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO","https")
AUTH_PASSWORD_VALIDATORS=[{"NAME":"django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},{"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator"},{"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"},{"NAME":"django.contrib.auth.password_validation.NumericPasswordValidator"}]

MEDIA_ROOT=BASE_DIR/"media"
MEDIA_URL="/media/"
DATA_UPLOAD_MAX_MEMORY_SIZE=2*1024*1024

PUBLIC_ORIGIN=os.getenv("PUBLIC_ORIGIN","")
PUBLIC_INDEXING=os.getenv("PUBLIC_INDEXING")=="1"

DEMO_SHIPPING_FEE=max(0,int(os.getenv("DEMO_SHIPPING_FEE","0")))
DEMO_FREE_SHIPPING_MIN=max(0,int(os.getenv("DEMO_FREE_SHIPPING_MIN","0")))

SECURE_CONTENT_TYPE_NOSNIFF=True
X_FRAME_OPTIONS="DENY"
SECURE_REFERRER_POLICY="same-origin"
SECURE_HSTS_SECONDS=int(os.getenv("DJANGO_HSTS_SECONDS","0")) if not DEBUG else 0
CSRF_TRUSTED_ORIGINS=[x for x in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS","").split(",") if x]
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE="Lax"
CSRF_COOKIE_SAMESITE="Lax"
