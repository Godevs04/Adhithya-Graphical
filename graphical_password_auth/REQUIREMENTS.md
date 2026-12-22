# REQUIREMENTS – Graphical Password Authentication System

**Project title:** Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

## 1. Goal
A Django web application where ordinary users authenticate by clicking five points, in order, on a
picture they chose during enrollment. Administrators monitor authentication activity, manage images
and unlock accounts. The project is an academic (educational) implementation, not certified
production authentication software.

## 2. Technology (fixed)
| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript ES6, Canvas API, Chart.js, Bootstrap Icons (all served locally from `static/vendor`) |
| Backend | Python 3.11+ (developed on 3.13), Django 5.2 |
| Database | SQLite |
| Images | Pillow |
| Credential encryption | `cryptography` – Fernet |
| Testing | Django TestCase / unittest, Selenium (headless Chrome) |

No React/Node/Docker/Redis/cloud APIs.

## 3. Roles
* **User** – register, verify e-mail, choose image, enroll/change graphical password, log in, view dashboard,
  profile, security history, evaluation, quiz, recover account, log out.
* **Administrator** – Django staff/superuser; separate admin login (username + password), admin dashboard,
  user management, image management, login activity, failed attempts, locked accounts, analytics,
  audit logs, settings view.

## 4. Functional modules
| # | Module | Key rules |
|---|---|---|
| 01 | Registration | full name, e-mail, username, mobile (optional), recovery password (hashed); unique username/e-mail; redirect to enrollment |
| 02 | Image gallery | 6 categories; only active images; admin upload with format/size/dimension validation; alt text |
| 03 | Enrollment | Canvas, 5 ordered points (configurable), undo/reset, confirm by repeating, normalized 0–1 coordinates, Fernet-encrypted storage |
| 04 | Graphical login | identifier → image → 5 clicks → server-side verify, tolerance = % of image diagonal, generic errors, decoy image for unknown accounts |
| 05 | Lockout | 5 consecutive failures → 5 min lock, DB-stored, admin unlock, atomic updates, request throttling |
| 06 | User dashboard | welcome, profile, image, status, last login, recent failures, success count, recent activity |
| 07 | Password management | confirm with recovery password, choose image, re-enroll, version increment |
| 08 | Login history | LoginAttempt records, never coordinates; own history for users, global for admin |
| 09 | Admin dashboard | 8 statistics, 4 Chart.js charts from real data, pagination/search/filters/confirm dialogs |
| 10 | Security awareness | 8 topics, comparison table, 5-question quiz with instant feedback |
| 11 | Evaluation | totals, success %, avg completion time, lockout events, date filters, limitations |
| 12 | Recovery | e-mail token link (Django token infrastructure, expiring), re-enroll, old credential invalidated |

## 5. Non-functional requirements
* Runs on a laptop with `pip install -r requirements.txt` + `python manage.py migrate`.
* Responsive UI (desktop and mobile), keyboard alternative for the canvas.
* Secrets in environment variables (`.env`, never committed).
* Beginner-readable code with comments on business logic.
