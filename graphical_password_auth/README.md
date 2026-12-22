# GraphiPass – Graphical Password Authentication System

**Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring**

An academic Django project. Ordinary users sign in by clicking **five points, in order, on a picture**
they chose during enrollment. The server verifies the clicks within a tolerance, stores the points
**encrypted with Fernet**, locks accounts after repeated failures and records every attempt for the
administrator dashboard and analytics.

> Educational implementation for academic demonstration. It is not a certified production
> authentication solution.

---

## 1. Features

| Module | What it does |
|---|---|
| Registration | Full name, e-mail, username, optional mobile, hashed recovery password, e-mail verification link |
| Image gallery | 12 images in 6 categories (Nature, Animals, Landscapes, Buildings, Abstract, Flowers) |
| Enrollment | HTML Canvas, 5 ordered points, undo/reset, numbered markers, tolerance circles, confirm step, keyboard support |
| Graphical login | Username/e-mail → image → 5 clicks; markers hidden; server-side verification; decoy image for unknown users |
| Tolerance | Click accepted within 5 % of the image diagonal (configurable) |
| Lockout | 5 consecutive failures → 5-minute lock (database-stored, transaction-safe), admin unlock, request throttling |
| User dashboard | Profile, image, enrollment status, last login, failures, success count, activity timeline |
| Password management | Re-enroll after confirming the recovery password; version number increases |
| Monitoring | Login history (never coordinates), audit log |
| Admin dashboard | 8 live statistics, 4 Chart.js charts, users, images, activity, failed attempts, locked accounts, audit logs, settings |
| Security awareness | 8 topics, comparison table, 5-question quiz with instant feedback |
| Evaluation | Attempts, success %, average completion time, lockout events, date filters |
| Recovery | Expiring, single-use e-mail link → enroll new graphical password |

## 2. Technology

Python 3.11+ (tested on 3.13) · Django 5.2 · SQLite · Pillow · cryptography (Fernet) · Bootstrap 5 ·
Bootstrap Icons · Chart.js · HTML5 Canvas · JavaScript ES6 · Selenium. Front-end libraries are stored in
`static/vendor/`, so the application works without internet access.

## 3. Installation (Windows / macOS / Linux)

```bash
cd graphical_password_auth
python -m venv .venv
# Windows:  .venv\Scripts\activate        macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

python manage.py generate_encryption_key --write   # creates .env with SECRET_KEY + Fernet key
python manage.py migrate                            # creates db.sqlite3 (+ 5 quiz questions)
python manage.py seed_demo --with-activity          # demo images, users, simulated history
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

`seed_demo` options: `--with-activity` simulates 14 days of login attempts (labelled as simulated demo data);
`--reset` removes demo users and all logs first.

## 4. Demo accounts (development only – synthetic data)

| Role | Username | Credential |
|---|---|---|
| Administrator | `admin` | password `Admin@Demo2025` (sign in at `/admin-dashboard/login/`) |
| User | `asha.demo` | image **Canal Houses**, points below |
| User | `priya.demo` | image **Canal Houses**, points below |
| User | `rahul.demo` | image **Hilltop Castle**, points below |
| Lockout test | `lockout.demo` | image **Hilltop Castle** – use it to demonstrate the 5-strike lockout |

Recovery password of every demo user: `Recover@Demo2025`.

**Canal Houses points (in order):** 1 top of the small red-domed tower · 2 the red door behind the boats ·
3 the large white boat in front (centre) · 4 the small white boat further back · 5 the tall wooden post on the right quay.

**Hilltop Castle points (in order):** 1 tip of the tallest spire · 2 top of the round white tower on the right ·
3 the small distant tower to the right · 4 the fork in the path on the green meadow · 5 the lake on the far left.

Do not show these credentials in the final presentation – register a fresh account during the demo instead.

## 5. Configuration (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `DJANGO_SECRET_KEY` | generated | Django signing key |
| `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` | generated | Fernet key for coordinates (separate from SECRET_KEY) |
| `GP_CLICK_POINTS` | 5 | points per graphical password |
| `GP_TOLERANCE_PERCENT` | 5 | tolerance radius, % of image diagonal |
| `GP_MAX_FAILED_ATTEMPTS` | 5 | failures before lockout |
| `GP_LOCKOUT_MINUTES` | 5 | lockout duration |
| `GP_THROTTLE_MAX_REQUESTS` / `GP_THROTTLE_WINDOW_SECONDS` | 20 / 60 | verification requests per IP per window |
| `EMAIL_BACKEND` | console | e-mails are printed in the terminal |

**Never commit `.env`.** If the encryption key is lost or changed, stored graphical passwords cannot be
decrypted and every user must re-enroll through account recovery.

### Real e-mail (SMTP)
Set in `.env`:
```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-address@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Production notes
Set `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`; serve over HTTPS
(secure cookies, HSTS and SSL redirect switch on automatically); run `python manage.py collectstatic`
and serve `/static/` and `/media/` from the web server.

## 6. Routes

| Area | Routes |
|---|---|
| Public | `/` `/about/` `/security-awareness/` `/quiz/` `/register/` `/login/` |
| Authentication | `/graphical-login/` `/graphical-verify/` (POST JSON) `/graphical-enrollment/` `/graphical-enrollment/save/` (POST JSON) `/graphical-password/change/` `/account/recovery/` `/logout/` (POST) |
| User | `/dashboard/` `/profile/` `/security-history/` `/evaluation/` |
| Admin | `/admin-dashboard/` `…/users/` `…/images/` `…/login-activity/` `…/failed-attempts/` `…/locked-accounts/` `…/analytics/` `…/audit-logs/` `…/settings/` `/admin-dashboard/login/` |
| Django admin | `/django-admin/` |

## 7. Tests

```bash
python manage.py test                      # 67 tests (62 unit/integration + 5 Selenium)
python scripts/run_tests_report.py         # same, and writes documentation/testing/test_results.md
```
Selenium tests use headless Google Chrome; Selenium Manager downloads the driver automatically.
Without Chrome they are reported as *skipped*.

## 8. Project structure

```
graphical_password_auth/
├── config/            settings, URLs
├── core/              landing/about pages, decorators, management commands, test helpers
├── accounts/          custom User model, registration, profile, e-mail verification, recovery
├── gallery/           AuthenticationImage model, upload validation
├── authentication/    GraphicalCredential, Fernet encryption, verification, enrollment & login views
├── security/          LoginAttempt, AccountLockout, SecurityAuditLog, lockout, throttling, analytics
├── dashboard/         user dashboard and administrator dashboard
├── awareness/         security awareness page, QuizQuestion, QuizResult
├── templates/ static/ media/
├── sample_images/     demo images + ATTRIBUTION.md
├── scripts/           screenshots, test report, document/presentation builders
├── tests/             Selenium browser tests
└── documentation/     academic documents, diagrams, screenshots, presentations
```

## 9. Regenerating documentation

```bash
pip install -r requirements-docs.txt
python scripts/capture_screenshots.py        # needs runserver + seed_demo
python scripts/render_diagrams.py            # Mermaid -> PNG (needs Node.js + Chrome)
python scripts/build_documents.py            # Markdown -> DOCX
python scripts/build_presentations.py        # PPTX decks
python scripts/assemble_submission.py        # creates ../FINAL_SUBMISSION
```

## 10. Image credits

Ten photographs from Unsplash (Unsplash License) – see `sample_images/ATTRIBUTION.md`. The two abstract
images are generated by `scripts/generate_abstract_images.py`.
