"""
python manage.py seed_demo

Creates (only if missing):
- a super admin account (username/password from --admin-user/--admin-password)
- a sample portfolio user "bivek" with placeholder content to edit in the admin
"""

import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import (
    Achievement, Certification, Education, Experience, Profile, Project, Service, SiteSettings, Skill, SocialLink,
    Testimonial,
)

User = get_user_model()


class Command(BaseCommand):
    help = "Create the admin account and a sample portfolio."

    def add_arguments(self, parser):
        parser.add_argument("--admin-user", default="admin")
        parser.add_argument("--admin-password", default="Admin@12345")
        parser.add_argument("--demo-user", default="bivek")
        parser.add_argument("--demo-password", default="Bivek@12345")

    @transaction.atomic
    def handle(self, *args, **o):
        admin, created = User.objects.get_or_create(
            username=o["admin_user"], defaults={"is_staff": True, "is_superuser": True, "email": "admin@example.com",
                                                "first_name": "Site", "last_name": "Admin"})
        if created:
            admin.set_password(o["admin_password"])
            admin.save()
            Profile.objects.filter(user=admin).update(is_published=False, full_name="Site Admin")
            self.stdout.write(self.style.SUCCESS(f"Admin created: {o['admin_user']} / {o['admin_password']}"))
        else:
            self.stdout.write(f"Admin '{o['admin_user']}' already exists, left unchanged.")

        if User.objects.filter(username=o["demo_user"]).exists():
            self.stdout.write(f"Demo user '{o['demo_user']}' already exists, left unchanged.")
            return

        user = User.objects.create_user(o["demo_user"], email="bivek@example.com", password=o["demo_password"],
                                        first_name="Bivek")
        p = user.profile  # created by the post_save signal
        p.slug = "bivek"
        p.full_name = "Bivek"
        p.headline = "Full-Stack Developer & UI Engineer"
        p.typing_roles = "Full-Stack Developer, Django Engineer, UI/UX Enthusiast, Problem Solver"
        p.tagline = ("I design and build fast, accessible and beautiful web products — "
                     "from pixel-perfect interfaces to scalable back-ends.")
        p.about = (
            "I'm a developer who loves turning complex problems into simple, elegant products. "
            "I work across the stack with Python, Django, JavaScript and modern CSS.\n\n"
            "This is sample text. Sign in to the admin to replace it with your own story, "
            "skills, projects and experience — every section of this page is editable."
        )
        p.location = "Kathmandu, Nepal"
        p.public_email = "bivek@example.com"
        p.phone = "+977 98XXXXXXXX"
        p.years_experience, p.projects_done, p.happy_clients, p.awards = 3, 25, 18, 4
        p.hire_rate = "From $30 / hour"
        p.footer_text = "Designed & built with Django."
        p.seo_description = "Portfolio of Bivek — full-stack developer building modern web products."
        p.save()

        SiteSettings.objects.update_or_create(pk=1, defaults={"home_profile": p})

        def add(model, rows):
            model.objects.bulk_create([model(profile=p, order=i, **r) for i, r in enumerate(rows)])

        add(SocialLink, [
            {"platform": "github", "url": "https://github.com/"},
            {"platform": "linkedin", "url": "https://www.linkedin.com/"},
            {"platform": "twitter", "url": "https://x.com/"},
            {"platform": "instagram", "url": "https://www.instagram.com/"},
        ])
        add(Skill, [
            {"name": "Python", "category": "Backend", "level": 92},
            {"name": "Django", "category": "Backend", "level": 90},
            {"name": "REST APIs", "category": "Backend", "level": 85},
            {"name": "PostgreSQL", "category": "Backend", "level": 78},
            {"name": "JavaScript", "category": "Frontend", "level": 88},
            {"name": "React", "category": "Frontend", "level": 80},
            {"name": "HTML & CSS", "category": "Frontend", "level": 94},
            {"name": "Tailwind CSS", "category": "Frontend", "level": 82},
            {"name": "Git & GitHub", "category": "Tools", "level": 90},
            {"name": "Docker", "category": "Tools", "level": 70},
            {"name": "Figma", "category": "Tools", "level": 75},
            {"name": "Linux", "category": "Tools", "level": 72},
        ])
        today = datetime.date.today()
        add(Experience, [
            {"role": "Full-Stack Developer", "company": "Sample Tech Pvt. Ltd.", "location": "Kathmandu",
             "employment_type": "Full-time", "start_date": datetime.date(today.year - 1, 4, 1), "is_current": True,
             "description": "Building customer-facing web apps with Django and React.",
             "highlights": "Shipped a dashboard used by 5,000+ users\nCut page load time by 40%\nMentored two junior developers"},
            {"role": "Junior Web Developer", "company": "Example Studio", "location": "Remote",
             "employment_type": "Contract", "start_date": datetime.date(today.year - 3, 1, 1),
             "end_date": datetime.date(today.year - 1, 3, 31),
             "description": "Built responsive websites and internal tools for small businesses.",
             "highlights": "Delivered 15+ client websites\nIntroduced automated deployments"},
        ])
        add(Education, [
            {"degree": "Bachelor's degree", "field": "Computer Science / IT", "institution": "Your University",
             "location": "Nepal", "start_year": today.year - 6, "end_year": today.year - 2,
             "description": "Replace with your own education details."},
        ])
        add(Project, [
            {"title": "Dynamic Portfolio CMS", "category": "Web App", "year": str(today.year), "is_featured": True,
             "summary": "Multi-user portfolio platform with an admin studio, analytics and themes.",
             "description": "Every section is managed from the admin. Users get their own page at /u/<name>/.",
             "tech_stack": "Django, SQLite, JavaScript, CSS", "repo_url": "https://github.com/"},
            {"title": "E-commerce Storefront", "category": "Web App", "year": str(today.year - 1),
             "summary": "A fast storefront with cart, checkout and an order dashboard.",
             "tech_stack": "Django, PostgreSQL, Stripe, HTMX", "live_url": "https://example.com/"},
            {"title": "Mobile Banking UI Kit", "category": "UI/UX", "year": str(today.year - 1),
             "summary": "A clean, accessible design system for a mobile banking app.",
             "tech_stack": "Figma, Design Tokens"},
            {"title": "Analytics Dashboard", "category": "Data", "year": str(today.year - 2),
             "summary": "Interactive charts and KPIs for sales and operations teams.",
             "tech_stack": "React, Chart.js, REST API"},
            {"title": "Task Automation Bot", "category": "Automation", "year": str(today.year - 2),
             "summary": "A bot that automates repetitive reporting tasks and saves hours each week.",
             "tech_stack": "Python, Playwright, Cron"},
            {"title": "Restaurant Website", "category": "Website", "year": str(today.year - 3),
             "summary": "Responsive website with online menu and table booking.",
             "tech_stack": "HTML, CSS, JavaScript"},
        ])
        add(Service, [
            {"title": "Web Development", "icon": "code",
             "description": "Fast, secure and scalable web applications built with Django and modern JavaScript."},
            {"title": "UI/UX Design", "icon": "design",
             "description": "Clean, accessible interfaces designed around your users and your brand."},
            {"title": "API & Integrations", "icon": "cloud",
             "description": "REST APIs and third-party integrations that connect your systems."},
            {"title": "Automation", "icon": "ai",
             "description": "Scripts and bots that remove repetitive work and reduce errors."},
        ])
        add(Testimonial, [
            {"name": "Sample Client", "position": "Product Manager", "company": "Example Co.", "rating": 5,
             "quote": "Delivered ahead of schedule with great attention to detail. Replace this with a real testimonial."},
            {"name": "Another Client", "position": "Founder", "company": "Startup Inc.", "rating": 5,
             "quote": "Clear communication and a beautiful end result. Our users love the new site."},
        ])
        add(Certification, [
            {"name": "Sample Certification", "issuer": "Issuing Organisation", "issue_date": datetime.date(today.year - 1, 6, 1),
             "credential_url": "https://example.com/"},
        ])
        add(Achievement, [
            {"title": "Hackathon finalist", "year": str(today.year - 1), "description": "Replace with your achievement."},
        ])

        self.stdout.write(self.style.SUCCESS(
            f"Sample portfolio created for '{o['demo_user']}' / {o['demo_password']} at /u/bivek/ (also the home page)."))
