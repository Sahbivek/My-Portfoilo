"""
Data model: every portfolio belongs to one Django user through `Profile`.
Each repeatable section (projects, skills, ...) is its own model with a foreign key to Profile,
so the admin can create a user and edit that user's whole portfolio.
"""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse

hex_color = RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Use a hex colour like #7C5CFF.")


class Profile(models.Model):
    class Theme(models.TextChoices):
        DARK = "dark", "Dark"
        LIGHT = "light", "Light"

    class HeroStyle(models.TextChoices):
        AURORA = "aurora", "Aurora gradient"
        GRID = "grid", "Neon grid"
        MINIMAL = "minimal", "Minimal"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    slug = models.SlugField("Public URL name", unique=True,
                            help_text="Letters, numbers and hyphens. The portfolio is shown at /u/your-name/")
    is_published = models.BooleanField("Published", default=True,
                                       help_text="Unpublished portfolios return 404 to visitors.")

    # Identity
    full_name = models.CharField(max_length=120)
    headline = models.CharField(max_length=160, blank=True, help_text="e.g. Full-Stack Developer & UI Engineer")
    typing_roles = models.CharField(
        max_length=300, blank=True,
        help_text="Comma-separated roles cycled with a typing effect, e.g. Developer, Designer, Problem solver")
    tagline = models.CharField(max_length=300, blank=True)
    about = models.TextField(blank=True, help_text="Paragraphs separated by a blank line.")
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    resume = models.FileField("Resume / CV (PDF)", upload_to="resumes/", blank=True)

    # Contact
    location = models.CharField(max_length=120, blank=True)
    public_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    available_for_work = models.BooleanField(default=True)
    availability_text = models.CharField(max_length=120, blank=True, default="Available for new projects")

    # Hire me
    show_hire = models.BooleanField("Show 'Hire me' button", default=True,
                                    help_text="Shown in the menu, hero and a hire section while 'available for work' is on.")
    hire_button_text = models.CharField(max_length=40, default="Hire me")
    hire_headline = models.CharField(max_length=160, default="Have a project in mind? Let's make it real.")
    hire_intro = models.TextField(blank=True, default="Tell me what you're building. I'll reply with ideas, a plan and an honest estimate.")
    hire_engagements = models.CharField(
        "Ways to hire me", max_length=200, blank=True, default="Freelance, Full-time, Contract, Consulting",
        help_text="Comma-separated. Visitors pick one in the hire form.")
    hire_rate = models.CharField("Rate", max_length=80, blank=True, help_text="e.g. From $35 / hour. Leave empty to hide.")
    hire_response_time = models.CharField(max_length=80, blank=True, default="Replies within 24 hours")
    hire_link = models.URLField("Booking link", blank=True,
                                help_text="Optional Calendly / Upwork / booking URL, shown as a 'Book a call' button.")

    # Stats counters
    years_experience = models.PositiveIntegerField(default=0)
    projects_done = models.PositiveIntegerField(default=0)
    happy_clients = models.PositiveIntegerField(default=0)
    awards = models.PositiveIntegerField(default=0)

    # Appearance
    primary_color = models.CharField(max_length=7, default="#7C5CFF", validators=[hex_color])
    accent_color = models.CharField(max_length=7, default="#00D4FF", validators=[hex_color])
    default_theme = models.CharField(max_length=10, choices=Theme.choices, default=Theme.DARK)
    hero_style = models.CharField(max_length=10, choices=HeroStyle.choices, default=HeroStyle.AURORA)

    # Section visibility
    show_about = models.BooleanField(default=True)
    show_stats = models.BooleanField(default=True)
    show_skills = models.BooleanField(default=True)
    show_experience = models.BooleanField(default=True)
    show_projects = models.BooleanField(default=True)
    show_services = models.BooleanField(default=True)
    show_education = models.BooleanField(default=True)
    show_certifications = models.BooleanField(default=True)
    show_achievements = models.BooleanField(default=True)
    show_testimonials = models.BooleanField(default=True)
    show_contact = models.BooleanField(default=True)

    # SEO
    seo_title = models.CharField(max_length=160, blank=True)
    seo_description = models.CharField(max_length=300, blank=True)
    footer_text = models.CharField(max_length=200, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} (/u/{self.slug}/)"

    def get_absolute_url(self):
        return reverse("portfolio:profile", args=[self.slug])

    @property
    def roles_list(self):
        return [r.strip() for r in self.typing_roles.split(",") if r.strip()]

    @property
    def engagements_list(self):
        return [e.strip() for e in self.hire_engagements.split(",") if e.strip()]

    @property
    def hire_enabled(self):
        return self.show_hire and self.available_for_work

    @property
    def about_paragraphs(self):
        return [p.strip() for p in self.about.replace("\r\n", "\n").split("\n\n") if p.strip()]

    @property
    def initials(self):
        return "".join(w[0] for w in self.full_name.split()[:2]).upper() or "?"


class Section(models.Model):
    """Common base for every repeatable portfolio section."""
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="%(class)s_items")
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers are shown first.")
    is_visible = models.BooleanField("Visible", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class SocialLink(Section):
    class Platform(models.TextChoices):
        GITHUB = "github", "GitHub"
        LINKEDIN = "linkedin", "LinkedIn"
        TWITTER = "twitter", "X / Twitter"
        FACEBOOK = "facebook", "Facebook"
        INSTAGRAM = "instagram", "Instagram"
        YOUTUBE = "youtube", "YouTube"
        DRIBBBLE = "dribbble", "Dribbble"
        BEHANCE = "behance", "Behance"
        MEDIUM = "medium", "Medium"
        WEBSITE = "website", "Website"

    platform = models.CharField(max_length=20, choices=Platform.choices)
    url = models.URLField()

    class Meta(Section.Meta):
        verbose_name = "social link"

    def __str__(self):
        return self.get_platform_display()


class Skill(Section):
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=60, default="General", help_text="Skills are grouped by category.")
    level = models.PositiveSmallIntegerField(default=80, validators=[MinValueValidator(0), MaxValueValidator(100)],
                                             help_text="0–100, shown as a progress bar.")

    class Meta(Section.Meta):
        ordering = ["category", "order", "id"]

    def __str__(self):
        return self.name


class Experience(Section):
    role = models.CharField(max_length=120)
    company = models.CharField(max_length=120)
    company_url = models.URLField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    employment_type = models.CharField(max_length=40, blank=True, help_text="Full-time, Contract, Internship…")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField("Current role", default=False)
    description = models.TextField(blank=True)
    highlights = models.TextField(blank=True, help_text="One achievement per line.")

    class Meta(Section.Meta):
        verbose_name_plural = "experience"
        ordering = ["order", "-start_date"]

    def __str__(self):
        return f"{self.role} at {self.company}"

    @property
    def highlight_list(self):
        return [h.strip(" -•") for h in self.highlights.splitlines() if h.strip()]


class Education(Section):
    degree = models.CharField(max_length=120)
    field = models.CharField(max_length=120, blank=True)
    institution = models.CharField(max_length=160)
    location = models.CharField(max_length=120, blank=True)
    start_year = models.PositiveIntegerField(null=True, blank=True)
    end_year = models.PositiveIntegerField(null=True, blank=True, help_text="Leave empty if ongoing.")
    grade = models.CharField(max_length=40, blank=True)
    description = models.TextField(blank=True)

    class Meta(Section.Meta):
        verbose_name_plural = "education"
        ordering = ["order", "-end_year"]

    def __str__(self):
        return f"{self.degree} – {self.institution}"


class Project(Section):
    title = models.CharField(max_length=140)
    category = models.CharField(max_length=60, default="Web", help_text="Used for the filter buttons.")
    summary = models.CharField(max_length=240)
    description = models.TextField(blank=True, help_text="Shown in the project details popup.")
    image = models.ImageField(upload_to="projects/", blank=True)
    tech_stack = models.CharField(max_length=300, blank=True, help_text="Comma-separated, e.g. Django, React, Docker")
    live_url = models.URLField(blank=True)
    repo_url = models.URLField(blank=True)
    year = models.CharField(max_length=10, blank=True)
    is_featured = models.BooleanField("Featured", default=False)

    def __str__(self):
        return self.title

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]


class Service(Section):
    class Icon(models.TextChoices):
        CODE = "code", "Code"
        DESIGN = "design", "Design"
        MOBILE = "mobile", "Mobile"
        CLOUD = "cloud", "Cloud"
        DATA = "data", "Data"
        AI = "ai", "AI"
        SHIELD = "shield", "Security"
        ROCKET = "rocket", "Launch"
        CHART = "chart", "Analytics"
        SUPPORT = "support", "Support"

    title = models.CharField(max_length=120)
    description = models.TextField()
    icon = models.CharField(max_length=20, choices=Icon.choices, default=Icon.CODE)

    def __str__(self):
        return self.title


class Testimonial(Section):
    name = models.CharField(max_length=120)
    position = models.CharField(max_length=120, blank=True)
    company = models.CharField(max_length=120, blank=True)
    quote = models.TextField()
    avatar = models.ImageField(upload_to="testimonials/", blank=True)
    rating = models.PositiveSmallIntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])

    def __str__(self):
        return f"{self.name} ({self.company})" if self.company else self.name

    @property
    def initials(self):
        return "".join(w[0] for w in self.name.split()[:2]).upper()


class Certification(Section):
    name = models.CharField(max_length=160)
    issuer = models.CharField(max_length=120)
    issue_date = models.DateField(null=True, blank=True)
    credential_url = models.URLField(blank=True)

    class Meta(Section.Meta):
        ordering = ["order", "-issue_date"]

    def __str__(self):
        return self.name


class Achievement(Section):
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    year = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    class Kind(models.TextChoices):
        MESSAGE = "message", "Message"
        HIRE = "hire", "Hire request"

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="messages")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.MESSAGE)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    body = models.TextField("Message")
    company = models.CharField(max_length=120, blank=True)
    engagement = models.CharField("Type of work", max_length=60, blank=True)
    budget = models.CharField(max_length=60, blank=True)
    timeline = models.CharField(max_length=60, blank=True)
    is_read = models.BooleanField("Read", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "contact message"

    def __str__(self):
        return f"{self.name}: {self.subject or self.body[:40]}"


class PageView(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="views")
    day = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = [("profile", "day")]
        ordering = ["-day"]


class SiteSettings(models.Model):
    """Singleton: which portfolio the home page ("/") shows."""
    home_profile = models.ForeignKey(Profile, null=True, blank=True, on_delete=models.SET_NULL,
                                     help_text="Portfolio shown at the site root. Empty = first published one.")
    show_directory = models.BooleanField("Show people directory at /people/", default=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "Site settings"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
