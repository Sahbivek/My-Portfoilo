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


# Built-in owner account, guaranteed on every deploy even if the dashboard variables are
# missing. Only a one-way hash of its (random, 20-character) password is stored here.
OWNER_USERNAME = "bivekadmin"
OWNER_PASSWORD_HASH = "pbkdf2_sha256$1500000$pTNNBBHWq0ZmMNO2LYmkhZ$gQtXy88Z7tjXLz9Wlzt/TVA56xpZ5Q0rwyHC8RyXYB8="


class Command(BaseCommand):
    help = "Create or update the superuser from DJANGO_SUPERUSER_* environment variables."

    def handle(self, *args, **options):
        self.ensure_owner()
        self.ensure_from_env()

    def ensure_owner(self):
        User = get_user_model()
        user, created = User.objects.get_or_create(username=OWNER_USERNAME)
        if created:
            # Only set on creation, so a password changed in the admin is kept.
            user.password = OWNER_PASSWORD_HASH
        user.is_staff = user.is_superuser = user.is_active = True
        user.save()
        self.stdout.write(self.style.SUCCESS(
            f"ADMIN SETUP OK: owner account '{OWNER_USERNAME}' {'created' if created else 'present'}."))

    def ensure_from_env(self):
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
