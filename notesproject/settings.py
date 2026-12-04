"""
Django settings. Created accordingly from:
https://docs.djangoproject.com/en/6.1/topics/settings/
https://docs.djangoproject.com/en/6.1/ref/settings/
https://docs.djangoproject.com/en/6.1/ref/settings/#databases
https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators
https://docs.djangoproject.com/en/6.1/howto/static-files/
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Flaw 2: hardcoded secret; the secure fix is shown below.
SECRET_KEY = "hardcoded-demo-secret-for-this-project"
# Fix for Flaw 2: read this from an environment variable or secret manager.
# SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "securityapp"]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware"]

ROOT_URLCONF = "notesproject.urls"

TEMPLATES = [
    {"BACKEND": "django.template.backends.django.DjangoTemplates",
     "DIRS": [BASE_DIR / "templates"],
     "APP_DIRS": True,
     "OPTIONS": {"context_processors": [
         "django.template.context_processors.request",
         "django.contrib.auth.context_processors.auth",
         "django.contrib.messages.context_processors.messages"]}}]

WSGI_APPLICATION = "notesproject.wsgi.application"

DATABASES = {
    "default": {"ENGINE": "django.db.backends.sqlite3",
                "NAME": BASE_DIR / "db.sqlite3"}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"}]

TIME_ZONE = "UTC"
USE_TZ = True

STATIC_URL = "static/"
