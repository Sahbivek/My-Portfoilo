"""
Automatic setup:
- After migrate: create the "Portfolio Editors" group with permission to manage portfolio content.
- When a user is created: give them a Profile, staff access and the editors group,
  so they can log into /admin/ and edit their own portfolio straight away.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver
from django.utils.text import slugify

EDITOR_GROUP = "Portfolio Editors"

# model -> allowed actions for editors (they only ever see their own rows; see admin.OwnerScopedMixin)
EDITOR_PERMS = {
    "profile": ["view", "change"],
    "sociallink": ["view", "add", "change", "delete"],
    "skill": ["view", "add", "change", "delete"],
    "experience": ["view", "add", "change", "delete"],
    "education": ["view", "add", "change", "delete"],
    "project": ["view", "add", "change", "delete"],
    "service": ["view", "add", "change", "delete"],
    "testimonial": ["view", "add", "change", "delete"],
    "certification": ["view", "add", "change", "delete"],
    "achievement": ["view", "add", "change", "delete"],
    "contactmessage": ["view", "change", "delete"],
}


def ensure_editor_group():
    group, _ = Group.objects.get_or_create(name=EDITOR_GROUP)
    codenames = [f"{action}_{model}" for model, actions in EDITOR_PERMS.items() for action in actions]
    perms = Permission.objects.filter(content_type__app_label="portfolio", codename__in=codenames)
    group.permissions.set(perms)
    return group


@receiver(post_migrate)
def setup_groups(sender, **kwargs):
    if sender.name == "portfolio":
        ensure_editor_group()


def unique_slug(base):
    from .models import Profile

    root = slugify(base) or "user"
    slug, n = root, 2
    while Profile.objects.filter(slug=slug).exists():
        slug, n = f"{root}-{n}", n + 1
    return slug


@receiver(post_save, sender=get_user_model())
def create_profile_for_new_user(sender, instance, created, raw=False, **kwargs):
    if not created or raw:
        return
    from .models import Profile

    full_name = instance.get_full_name() or instance.username
    Profile.objects.get_or_create(
        user=instance,
        defaults={"slug": unique_slug(instance.username), "full_name": full_name,
                  "public_email": instance.email or ""},
    )
    if not instance.is_superuser:
        # update() avoids re-triggering this signal
        sender.objects.filter(pk=instance.pk).update(is_staff=True)
        instance.is_staff = True
        instance.groups.add(ensure_editor_group())
