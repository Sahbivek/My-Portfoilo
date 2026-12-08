"""
Create (or update) the admin account from environment variables, so a host with no shell
(e.g. Render's free plan) still gets a working /admin/ login.

    DJANGO_SUPERUSER_USERNAME   required, otherwise the command does nothing
    DJANGO_SUPERUSER_PASSWORD   required, otherwise the command does nothing
    DJANGO_SUPERUSER_EMAIL      optional

Safe to run on every deploy: the password is reset to the environment value each time,
so changing the variable in the host's dashboard changes the login.
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or update the superuser from DJANGO_SUPERUSER_* environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()

        if not username or not password:
            self.stdout.write("DJANGO_SUPERUSER_USERNAME/PASSWORD not set; skipping admin setup.")
            return

        User = get_user_model()
        user = User.objects.filter(username=username).first()
        created = user is None
        if created:
            user = User(username=username)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        if email:
            user.email = email
        user.set_password(password)
        user.save()

        action = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(f"Superuser '{username}' {action}."))
