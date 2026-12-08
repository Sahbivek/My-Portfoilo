# Dynamic Portfolio (Django)

A modern, multi-user portfolio website. **Every piece of content is managed from the admin**:
create a user, and they get their own portfolio page that they (or the super admin) edit at `/admin/`.

## Run it locally

**Windows, one click:** double-click `run.bat`.
It creates the virtual environment on first run, applies migrations, creates the starter accounts and
opens http://127.0.0.1:8000/.

**Manually:**

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # admin account + sample portfolio
python manage.py runserver
```

| Page | URL |
| --- | --- |
| Home (default portfolio) | http://127.0.0.1:8000/ |
| A user's portfolio | http://127.0.0.1:8000/u/&lt;name&gt;/ |
| People directory | http://127.0.0.1:8000/people/ |
| Admin (Portfolio Studio) | http://127.0.0.1:8000/admin/ |

### Starter accounts (change the passwords after first login)

| Role | Username | Password |
| --- | --- | --- |
| Super admin | `admin` | `Admin@12345` |
| Portfolio user (sample) | `bivek` | `Bivek@12345` |

Change a password in the admin: top-right user menu → *Change password*, or *Users → (user) → Password*.

## How to manage portfolios

1. Sign in at `/admin/` as **admin**.
2. **Users → Add user**: enter username, name, email and password. A portfolio profile is created
   automatically and the user can sign in straight away.
3. **Profiles (all sections)** → open a profile. One page holds the whole portfolio:
   - **General** tabs: Identity, Contact, Stats, Appearance (colours, dark/light, hero style),
     Sections (show/hide), SEO & footer, Owner.
   - **Section tabs**: Projects, Skills, Experience, Education, Services, Testimonials,
     Certifications, Achievements, Social links. Drag rows to reorder; untick *Visible* to hide one.
4. Save, then click **View on site**.

**Roles**
- *Super admin*: creates users, edits every portfolio, chooses the home-page portfolio
  (**Site settings**), reads every inbox.
- *Editor* (every other user): sees and edits only their own portfolio and messages.

**Inbox**: messages sent through a portfolio's contact form appear under **Contact messages**
(with an unread badge) for that portfolio's owner.

**Dashboard**: views over the last 14 days, unread messages, a profile-completeness checklist and
quick links.

## Features

- Animated aurora / neon-grid hero, particle network background, cursor glow, glassmorphism cards
- Typing effect for roles, animated counters and skill bars, scroll-reveal animations
- Dark / light theme toggle (remembered per visitor) plus per-portfolio brand colours
- Project filters by category and a details popup for each project
- Experience timeline, services, education, certifications, achievements, testimonial slider
- AJAX contact form with validation and spam honeypot, saved to the admin inbox
- Downloadable CV, social links, SEO/Open Graph tags, responsive down to small phones,
  respects "reduce motion"
- Page-view analytics per portfolio

## Project structure

```
config/            Django settings, URLs, admin theme (UNFOLD) settings
portfolio/
  models.py        Profile + one model per section
  admin.py         Admin screens and per-user permissions
  dashboard.py     Admin dashboard data, inbox badge
  signals.py       New user -> profile + editor role
  views.py, urls.py, forms.py
  templatetags/    SVG icons and helpers
  management/commands/seed_demo.py
templates/
  portfolio/       base, portfolio, directory, empty
  portfolio/sections/  one file per section (hero, about, skills, ...)
  admin/index.html Admin dashboard
static/portfolio/  css/style.css, css/admin-extra.css, js/main.js, img/
media/             Uploaded photos, project images and CVs
```

## Going live later

Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` and `DJANGO_ALLOWED_HOSTS=yourdomain.com`, run
`python manage.py collectstatic`, and serve with a production server (e.g. gunicorn/waitress behind
nginx). Uploaded media must then be served by the web server.
