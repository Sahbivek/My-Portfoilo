#!/usr/bin/env bash
# Render start script: prepare the database, create the admin login, then start the web server.
set -o errexit

python manage.py migrate --no-input
python manage.py ensure_superuser
exec gunicorn config.wsgi:application
