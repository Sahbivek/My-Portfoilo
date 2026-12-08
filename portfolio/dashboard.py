"""Admin dashboard data, sidebar badge and permission callbacks used by the UNFOLD settings."""

import datetime

from django.db.models import Sum
from django.urls import reverse
from django.utils import timezone

from .models import ContactMessage, PageView, Profile


def is_superuser(request):
    return request.user.is_superuser


def unread_badge(request):
    qs = ContactMessage.objects.filter(is_read=False)
    if not request.user.is_superuser:
        qs = qs.filter(profile__user=request.user)
    n = qs.count()
    return str(n) if n else ""


COMPLETENESS_CHECKS = [
    ("Headline", lambda p: bool(p.headline)),
    ("About text", lambda p: len(p.about) > 80),
    ("Photo", lambda p: bool(p.avatar)),
    ("Resume", lambda p: bool(p.resume)),
    ("Contact email", lambda p: bool(p.public_email)),
    ("3+ projects", lambda p: p.project_items.count() >= 3),
    ("5+ skills", lambda p: p.skill_items.count() >= 5),
    ("Experience", lambda p: p.experience_items.exists()),
    ("Social links", lambda p: p.sociallink_items.exists()),
    ("Testimonial", lambda p: p.testimonial_items.exists()),
]


def dashboard_callback(request, context):
    user = request.user
    profiles = Profile.objects.all() if user.is_superuser else Profile.objects.filter(user=user)
    today = timezone.localdate()
    start = today - datetime.timedelta(days=13)

    views = PageView.objects.filter(profile__in=profiles, day__gte=start)
    by_day = {d["day"]: d["total"] for d in views.values("day").annotate(total=Sum("count"))}
    days = [start + datetime.timedelta(days=i) for i in range(14)]
    series = [by_day.get(d, 0) for d in days]
    peak = max(series) or 1

    msgs = ContactMessage.objects.filter(profile__in=profiles)
    my = profiles.filter(user=user).first()

    checklist = []
    if my:
        checklist = [{"label": label, "done": check(my)} for label, check in COMPLETENESS_CHECKS]

    context.update({
        "pf_is_admin": user.is_superuser,
        "pf_my_profile": my,
        "pf_edit_url": reverse("admin:portfolio_profile_change", args=[my.pk]) if my else None,
        "pf_kpis": [
            {"label": "Portfolio views (14 days)", "value": sum(series), "icon": "visibility"},
            {"label": "Unread messages", "value": msgs.filter(is_read=False).count(), "icon": "mark_email_unread"},
            {"label": "Projects", "value": sum(p.project_items.count() for p in profiles), "icon": "rocket"},
            {"label": "Portfolios" if user.is_superuser else "Skills",
             "value": profiles.count() if user.is_superuser else (my.skill_items.count() if my else 0),
             "icon": "group" if user.is_superuser else "bolt"},
        ],
        "pf_chart": [{"day": d.strftime("%d %b"), "value": v, "pct": round(v * 100 / peak)} for d, v in zip(days, series)],
        "pf_messages": msgs.select_related("profile")[:6],
        "pf_checklist": checklist,
        "pf_completeness": round(100 * sum(c["done"] for c in checklist) / len(checklist)) if checklist else 0,
        "pf_profiles": profiles.select_related("user")[:8] if user.is_superuser else [],
    })
    return context
