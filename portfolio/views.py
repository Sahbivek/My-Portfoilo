from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ContactForm, HireForm
from .models import ContactMessage, PageView, Profile, SiteSettings


def _published(qs=None):
    return (qs or Profile.objects).filter(is_published=True, user__is_active=True)


def _visible(manager):
    return manager.filter(is_visible=True)


def _count_view(request, profile):
    # Don't count the owner looking at their own page.
    if request.user.is_authenticated and request.user.pk == profile.user_id:
        return
    view, _ = PageView.objects.get_or_create(profile=profile, day=timezone.localdate())
    PageView.objects.filter(pk=view.pk).update(count=F("count") + 1)


def render_portfolio(request, profile):
    hidden = not profile.is_published or not profile.user.is_active
    if hidden and not (request.user.is_authenticated and
                       (request.user.is_superuser or request.user.pk == profile.user_id)):
        raise Http404("Portfolio not found")
    _count_view(request, profile)

    skills = list(_visible(profile.skill_items))
    skill_groups = {}
    for s in skills:
        skill_groups.setdefault(s.category, []).append(s)

    projects = list(_visible(profile.project_items))
    context = {
        "p": profile,
        "socials": _visible(profile.sociallink_items),
        "skill_groups": skill_groups,
        "skill_marquee": [s.name for s in skills],
        "experience": _visible(profile.experience_items),
        "education": _visible(profile.education_items),
        "projects": projects,
        "project_categories": sorted({p.category for p in projects}),
        "services": _visible(profile.service_items),
        "testimonials": _visible(profile.testimonial_items),
        "certifications": _visible(profile.certification_items),
        "achievements": _visible(profile.achievement_items),
        "form": ContactForm(),
        "can_edit": request.user.is_authenticated and (request.user.is_superuser or request.user.pk == profile.user_id),
    }
    return render(request, "portfolio/portfolio.html", context)


def home(request):
    site = SiteSettings.load()
    profile = site.home_profile if site.home_profile and site.home_profile.is_published else _published().first()
    if not profile:
        return render(request, "portfolio/empty.html", status=200)
    return render_portfolio(request, profile)


def profile_page(request, slug):
    return render_portfolio(request, get_object_or_404(Profile.objects.select_related("user"), slug=slug))


def directory(request):
    if not SiteSettings.load().show_directory:
        raise Http404()
    people = _published().prefetch_related("project_items")
    return render(request, "portfolio/directory.html", {"people": people})


@login_required
def my_portfolio(request):
    profile = Profile.objects.filter(user=request.user).first()
    if not profile:
        return redirect("admin:index")
    return redirect(profile.get_absolute_url())


@require_POST
def contact(request, slug):
    profile = get_object_or_404(_published(), slug=slug)
    is_hire = request.POST.get("kind") == ContactMessage.Kind.HIRE and profile.hire_enabled
    form = HireForm(request.POST, profile=profile) if is_hire else ContactForm(request.POST)
    thanks = "Thanks! Your request has been sent." if is_hire else "Thanks! Your message has been sent."
    if form.data.get("website"):  # honeypot filled -> pretend success, store nothing
        return JsonResponse({"ok": True, "message": thanks})
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": {k: [str(e) for e in v] for k, v in form.errors.items()}},
                            status=400)
    msg = form.save(commit=False)
    msg.profile = profile
    if is_hire:
        msg.kind = ContactMessage.Kind.HIRE
        msg.subject = f"Hire request: {msg.engagement}"[:200]
    msg.save()
    first = msg.name.split()[0]
    if is_hire:
        note = profile.hire_response_time.rstrip(".") if profile.hire_response_time else "I'll be in touch soon"
        return JsonResponse({"ok": True, "message": f"Thanks {first}! Your hire request is in. {note}."})
    return JsonResponse({"ok": True, "message": f"Thanks {first}! Your message has been sent."})
