"""
Admin ("Portfolio Studio").

- Superusers manage everything: create users, edit any portfolio, site settings.
- Every other user is an editor: they see and edit only their own profile and its sections.
"""

from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, StackedInline, TabularInline
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import (
    Achievement, Certification, ContactMessage, Education, Experience, Profile, Project, Service,
    SiteSettings, Skill, SocialLink, Testimonial,
)

User = get_user_model()


def own_profile(request):
    return Profile.objects.filter(user=request.user).first()


# ---------------------------------------------------------------------------
# Owner scoping
# ---------------------------------------------------------------------------
class OwnerScopedMixin:
    """Limit editors to rows that belong to their own profile; superusers see all."""

    owner_path = "profile__user"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(**{self.owner_path: request.user})

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "profile" and not request.user.is_superuser:
            kwargs["queryset"] = Profile.objects.filter(user=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        profile = own_profile(request)
        if profile and "profile" not in initial:
            initial["profile"] = profile.pk
        return initial

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            obj.profile = own_profile(request)
        super().save_model(request, obj, form, change)

    def get_list_filter(self, request):
        filters = list(super().get_list_filter(request))
        if not request.user.is_superuser and "profile" in filters:
            filters.remove("profile")
        return filters

    def get_list_display(self, request):
        cols = list(super().get_list_display(request))
        if not request.user.is_superuser and "profile" in cols:
            cols.remove("profile")
        return cols


class SectionAdmin(OwnerScopedMixin, ModelAdmin):
    ordering_field = "order"
    hide_ordering_field = True
    list_filter = ["profile", "is_visible"]
    list_filter_submit = True
    warn_unsaved_form = True


# ---------------------------------------------------------------------------
# Inlines for the all-in-one profile page (one tab per section)
# ---------------------------------------------------------------------------
class SectionInline:
    extra = 0
    tab = True
    ordering_field = "order"
    hide_ordering_field = True
    show_count = True


class SocialLinkInline(SectionInline, TabularInline):
    model = SocialLink
    fields = ["platform", "url", "is_visible", "order"]


class SkillInline(SectionInline, TabularInline):
    model = Skill
    fields = ["name", "category", "level", "is_visible", "order"]


class ExperienceInline(SectionInline, StackedInline):
    model = Experience
    fields = [("role", "company"), ("employment_type", "location"), ("start_date", "end_date", "is_current"),
              "company_url", "description", "highlights", ("is_visible", "order")]


class EducationInline(SectionInline, StackedInline):
    model = Education
    fields = [("degree", "field"), ("institution", "location"), ("start_year", "end_year", "grade"),
              "description", ("is_visible", "order")]


class ProjectInline(SectionInline, StackedInline):
    model = Project
    fields = [("title", "category", "year"), "summary", "description", "image", "tech_stack",
              ("live_url", "repo_url"), ("is_featured", "is_visible", "order")]


class ServiceInline(SectionInline, TabularInline):
    model = Service
    fields = ["title", "icon", "description", "is_visible", "order"]


class TestimonialInline(SectionInline, StackedInline):
    model = Testimonial
    fields = [("name", "position", "company"), "quote", ("avatar", "rating"), ("is_visible", "order")]


class CertificationInline(SectionInline, TabularInline):
    model = Certification
    fields = ["name", "issuer", "issue_date", "credential_url", "is_visible", "order"]


class AchievementInline(SectionInline, TabularInline):
    model = Achievement
    fields = ["title", "year", "description", "is_visible", "order"]


# ---------------------------------------------------------------------------
# Profile (one page = the whole portfolio)
# ---------------------------------------------------------------------------
@admin.register(Profile)
class ProfileAdmin(OwnerScopedMixin, ModelAdmin):
    owner_path = "user"
    warn_unsaved_form = True
    list_display = ["portfolio", "headline", "user", "is_published", "available_for_work", "updated_at", "open_site"]
    list_filter = ["is_published", "available_for_work"]
    search_fields = ["full_name", "slug", "user__username", "headline"]
    readonly_fields = ["open_site"]
    inlines = [ProjectInline, SkillInline, ExperienceInline, EducationInline, ServiceInline, TestimonialInline,
               CertificationInline, AchievementInline, SocialLinkInline]
    fieldsets = [
        ("Identity", {"classes": ["tab"], "fields": [
            ("full_name", "slug"), "headline", "typing_roles", "tagline", "about", ("avatar", "resume"),
            ("is_published", "open_site")]}),
        ("Contact", {"classes": ["tab"], "fields": [
            ("public_email", "phone"), "location", ("available_for_work", "availability_text")]}),
        ("Hire me", {"classes": ["tab"], "fields": [
            ("show_hire", "hire_button_text"), "hire_headline", "hire_intro", "hire_engagements",
            ("hire_rate", "hire_response_time"), "hire_link"]}),
        ("Stats", {"classes": ["tab"], "fields": [
            ("years_experience", "projects_done"), ("happy_clients", "awards")]}),
        ("Appearance", {"classes": ["tab"], "fields": [
            ("primary_color", "accent_color"), ("default_theme", "hero_style")]}),
        ("Sections", {"classes": ["tab"], "fields": [
            ("show_about", "show_stats", "show_skills"), ("show_experience", "show_projects", "show_services"),
            ("show_education", "show_certifications", "show_achievements"), ("show_testimonials", "show_contact")]}),
        ("SEO & footer", {"classes": ["tab"], "fields": ["seo_title", "seo_description", "footer_text"]}),
        ("Owner", {"classes": ["tab"], "fields": ["user"]}),
    ]

    def get_fieldsets(self, request, obj=None):
        fs = super().get_fieldsets(request, obj)
        if not request.user.is_superuser:
            fs = [f for f in fs if f[0] != "Owner"]
        return fs

    def has_add_permission(self, request):
        # Profiles are created automatically with each user.
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def changelist_view(self, request, extra_context=None):
        # Editors have exactly one profile: take them straight to it.
        if not request.user.is_superuser:
            profile = own_profile(request)
            if profile:
                return redirect(reverse("admin:portfolio_profile_change", args=[profile.pk]))
        return super().changelist_view(request, extra_context)

    @display(description="Portfolio", ordering="full_name", header=True)
    def portfolio(self, obj):
        return obj.full_name, f"/u/{obj.slug}/"

    @display(description="Live page")
    def open_site(self, obj):
        if not obj or not obj.pk:
            return "-"
        return format_html('<a href="{}" target="_blank" class="text-primary-600 font-semibold">Open /u/{}/ ↗</a>',
                           obj.get_absolute_url(), obj.slug)


# ---------------------------------------------------------------------------
# Individual section lists (handy for bulk edits and search)
# ---------------------------------------------------------------------------
@admin.register(Project)
class ProjectAdmin(SectionAdmin):
    list_display = ["title", "category", "profile", "year", "is_featured", "is_visible"]
    list_editable = ["is_featured", "is_visible"]
    list_filter = ["profile", "category", "is_featured", "is_visible"]
    search_fields = ["title", "summary", "tech_stack"]


@admin.register(Skill)
class SkillAdmin(SectionAdmin):
    list_display = ["name", "category", "level", "profile", "is_visible"]
    list_editable = ["level", "is_visible"]
    list_filter = ["profile", "category", "is_visible"]
    search_fields = ["name", "category"]


@admin.register(Experience)
class ExperienceAdmin(SectionAdmin):
    list_display = ["role", "company", "profile", "start_date", "end_date", "is_current", "is_visible"]
    search_fields = ["role", "company"]


@admin.register(Education)
class EducationAdmin(SectionAdmin):
    list_display = ["degree", "institution", "profile", "start_year", "end_year", "is_visible"]
    search_fields = ["degree", "institution"]


@admin.register(Service)
class ServiceAdmin(SectionAdmin):
    list_display = ["title", "icon", "profile", "is_visible"]
    search_fields = ["title"]


@admin.register(Testimonial)
class TestimonialAdmin(SectionAdmin):
    list_display = ["name", "company", "rating", "profile", "is_visible"]
    search_fields = ["name", "company", "quote"]


@admin.register(Certification)
class CertificationAdmin(SectionAdmin):
    list_display = ["name", "issuer", "issue_date", "profile", "is_visible"]
    search_fields = ["name", "issuer"]


@admin.register(Achievement)
class AchievementAdmin(SectionAdmin):
    list_display = ["title", "year", "profile", "is_visible"]
    search_fields = ["title"]


@admin.register(SocialLink)
class SocialLinkAdmin(SectionAdmin):
    list_display = ["platform", "url", "profile", "is_visible"]
    list_filter = ["profile", "platform"]


# ---------------------------------------------------------------------------
# Inbox
# ---------------------------------------------------------------------------
@admin.register(ContactMessage)
class ContactMessageAdmin(OwnerScopedMixin, ModelAdmin):
    list_display = ["sender", "kind_label", "subject", "profile", "created_at", "read_state"]
    list_filter = ["kind", "is_read", "profile"]
    list_filter_submit = True
    search_fields = ["name", "email", "subject", "body"]
    readonly_fields = ["profile", "kind", "name", "email", "company", "subject", "engagement", "budget", "timeline",
                       "body", "created_at"]

    def get_fields(self, request, obj=None):
        fields = ["profile", "kind", ("name", "email")]
        if obj and obj.kind == ContactMessage.Kind.HIRE:
            fields += ["company", ("engagement", "budget", "timeline")]
        return fields + ["subject", "body", "created_at", "is_read"]

    @display(description="Type", label={"Hire request": "primary", "Message": "info"})
    def kind_label(self, obj):
        return obj.get_kind_display()
    actions = ["mark_read", "mark_unread"]
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        ContactMessage.objects.filter(pk=object_id, is_read=False).update(is_read=True)
        return super().change_view(request, object_id, form_url, extra_context)

    @display(description="From", header=True)
    def sender(self, obj):
        return obj.name, obj.email

    @display(description="Status", label={"Unread": "warning", "Read": "success"})
    def read_state(self, obj):
        return "Read" if obj.is_read else "Unread"

    @admin.action(description="Mark selected as read")
    def mark_read(self, request, queryset):
        n = queryset.update(is_read=True)
        self.message_user(request, f"{n} message(s) marked as read.", messages.SUCCESS)

    @admin.action(description="Mark selected as unread")
    def mark_unread(self, request, queryset):
        n = queryset.update(is_read=False)
        self.message_user(request, f"{n} message(s) marked as unread.", messages.SUCCESS)


# ---------------------------------------------------------------------------
# Site settings (singleton)
# ---------------------------------------------------------------------------
@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    list_display = ["__str__", "home_profile", "show_directory"]

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser and not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return redirect(reverse("admin:portfolio_sitesettings_change", args=[obj.pk]))


# ---------------------------------------------------------------------------
# Users & groups with the Unfold look
# ---------------------------------------------------------------------------
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm
    list_display = ["account", "email", "role", "is_active", "last_login", "portfolio_link"]
    list_filter = ["is_superuser", "is_active", "groups"]
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "first_name", "last_name", "email", "password1", "password2"),
            "description": "A portfolio profile is created automatically. The new user can sign in at /admin/ "
                           "and edit only their own portfolio.",
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.first_name = form.cleaned_data.get("first_name", "")
            obj.last_name = form.cleaned_data.get("last_name", "")
            obj.email = form.cleaned_data.get("email", "")
        super().save_model(request, obj, form, change)

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs["fields"] = ["username", "first_name", "last_name", "email", "password1", "password2"]
        return super().get_form(request, obj, **kwargs)

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    @display(description="User", header=True, ordering="username")
    def account(self, obj):
        return obj.get_full_name() or obj.username, obj.username

    @display(description="Role", label={"Super admin": "danger", "Editor": "info"})
    def role(self, obj):
        return "Super admin" if obj.is_superuser else "Editor"

    @display(description="Portfolio")
    def portfolio_link(self, obj):
        profile = getattr(obj, "profile", None)
        if not profile:
            return "-"
        edit = reverse("admin:portfolio_profile_change", args=[profile.pk])
        return format_html('<a href="{}" class="text-primary-600 font-semibold">Edit</a> · '
                           '<a href="{}" target="_blank">View ↗</a>', edit, profile.get_absolute_url())


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass
