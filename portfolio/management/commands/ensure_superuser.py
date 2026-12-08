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
        # Stripped: a space pasted by accident into the dashboard would otherwise make the
        # password impossible to type at the login page.
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "").strip()
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()

        missing = [name for name, value in (("DJANGO_SUPERUSER_USERNAME", username),
                                            ("DJANGO_SUPERUSER_PASSWORD", password)) if not value]
        if missing:
            self.stdout.write(self.style.WARNING(
                f"ADMIN SETUP SKIPPED: environment variable(s) not set: {', '.join(missing)}"))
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
        works = User.objects.get(pk=user.pk).check_password(password)
        self.stdout.write(self.style.SUCCESS(
            f"ADMIN SETUP OK: superuser '{username}' {action}; "
            f"login with the DJANGO_SUPERUSER_PASSWORD value {'verified' if works else 'FAILED'}."))
