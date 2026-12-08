"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

import django
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# On Render, prepare everything at startup so the site works whatever the dashboard's
# build/start commands are: static files, database tables, and the admin login
# (from the DJANGO_SUPERUSER_* environment variables).
# This must run BEFORE get_wsgi_application(): WhiteNoise indexes the static files
# folder once when the app is created, so files collected later would give 404s.
if os.environ.get("RENDER"):
    from django.core.management import call_command

    django.setup()
    call_command("collectstatic", interactive=False, verbosity=0)
    call_command("migrate", interactive=False, verbosity=1)
    call_command("ensure_superuser")

application = get_wsgi_application()
