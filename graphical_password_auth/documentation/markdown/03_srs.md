# System Requirements Specification

Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

**Application name:** GraphiPass

**Document type:** System Requirements Specification (SRS), structured after IEEE 830 / ISO/IEC/IEEE 29148

**Status:** Describes the completed, tested educational implementation (67 of 67 automated tests passed)

<!-- pagebreak -->

## 1. Introduction

### 1.1 Purpose

This document specifies the functional and non-functional requirements of GraphiPass, a web application in which ordinary users sign in by clicking five points, in the correct order, on an image they selected during enrollment. The document is written for the project guide, the external examiner, testers and any student who maintains the code. Every requirement in this document corresponds to behaviour that exists in the submitted source code.

### 1.2 Scope

GraphiPass is an educational implementation built with Python, Django and SQLite. It provides:

- User registration with a hashed recovery password and e-mail verification.
- An image gallery of authentication images grouped into six categories.
- Graphical password enrollment on an HTML Canvas, with a confirmation step.
- Graphical login with server-side, ordered, tolerance-based click-point verification.
- Fernet encryption of stored click points.
- Temporary account lockout after repeated failures, plus request throttling.
- Login history, audit logs, a user dashboard and an administrator dashboard with Chart.js charts.
- A security awareness page, an educational quiz and an evaluation (analytics) page.
- Account recovery through an expiring, single-use e-mail link.

The system is an educational implementation, not a certified authentication product. It is intended for academic demonstration on a single computer or a small local network.

### 1.3 Definitions, acronyms and abbreviations

| Term | Meaning |
|---|---|
| Graphical password | An ordered sequence of five click points on one chosen authentication image |
| Click point | One position on the image, stored as normalised coordinates (x, y) between 0 and 1 |
| Normalised coordinates | Position measured relative to the displayed picture: x = 0 is the left edge and x = 1 the right edge, independent of screen size |
| Tolerance | Maximum allowed distance between a login click and the enrolled point: 5 % of the image diagonal by default |
| Enrollment | The process of choosing an image and creating (and confirming) the graphical password |
| Login challenge | Session data that remembers which identifier and image were shown during login; valid for 300 seconds |
| Recovery password | A conventional password chosen at registration, stored as a hash, used only to confirm a graphical password change |
| Lockout | Temporary blocking of an account after 5 consecutive failed attempts, for 5 minutes by default |
| Throttling | Limiting the number of requests from one IP address within a time window (20 requests per 60 seconds by default) |
| Decoy image | A stable image shown for an unknown username so that real and fake accounts look the same |
| Fernet | Authenticated symmetric encryption from the Python `cryptography` library (AES-128-CBC with HMAC-SHA256) |
| CSRF | Cross-Site Request Forgery |
| RBAC | Role-Based Access Control |
| ORM | Object-Relational Mapper (Django models) |
| PBKDF2 | Password-Based Key Derivation Function 2, Django's default password hasher |
| SRS | System Requirements Specification |
| FR / NFR | Functional Requirement / Non-Functional Requirement |
| JSON | JavaScript Object Notation |

### 1.4 References

- IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications.
- ISO/IEC/IEEE 29148:2018, Systems and software engineering – Life cycle processes – Requirements engineering.
- Django 5.2 documentation (authentication, sessions, CSRF, security), djangoproject.com.
- Python `cryptography` library documentation, Fernet section.
- Wiedenbeck S. et al., "PassPoints: Design and longitudinal evaluation of a graphical password system", International Journal of Human-Computer Studies, 2005.
- Project files: `README.md`, `REQUIREMENTS.md`, `documentation/testing/test_results.md`.

### 1.5 Overview of this document

Section 2 gives the overall description of the product. Section 3 lists the functional requirements, grouped by the twelve modules. Section 4 lists the non-functional requirements. Section 5 describes the external interfaces, including the two JSON endpoints. Sections 6 and 7 describe database and security requirements. Sections 8 and 9 list constraints and assumptions. The appendix contains the complete route table.

<!-- pagebreak -->

## 2. Overall description

### 2.1 Product perspective

GraphiPass is a self-contained Django web application. It follows Django's Model-Template-View pattern and is divided into seven Django apps:

| App | Responsibility |
|---|---|
| `core` | Landing and about pages, access-control decorators, management commands (`generate_encryption_key`, `seed_demo`), error pages |
| `accounts` | Custom `User` model, registration, profile, e-mail verification, account recovery |
| `gallery` | `AuthenticationImage` model and upload validation |
| `authentication` | `GraphicalCredential` model, Fernet encryption, point validation, enrollment and login views |
| `security` | `LoginAttempt`, `AccountLockout`, `SecurityAuditLog`, lockout, throttling, analytics, security history and evaluation pages |
| `dashboard` | User dashboard and administrator dashboard |
| `awareness` | Security awareness page, `QuizQuestion`, `QuizResult` |

The browser (HTML5, Bootstrap 5, JavaScript ES6, Canvas API, Chart.js) communicates with the Django server over HTTP. All data is stored in one SQLite file, `db.sqlite3`. Uploaded images are stored under `media/authentication_images/`. Front-end libraries are stored in `static/vendor/`, so no internet connection is needed at run time.

### 2.2 Product functions

- Register an account and continue directly to graphical password enrollment.
- Choose an image from a filtered gallery of active images.
- Create five ordered click points with undo, reset, numbered markers and tolerance circles, then confirm them once with markers hidden.
- Sign in in two steps: enter username or e-mail, then click the five points on the image (no markers shown).
- Lock an account for 5 minutes after 5 consecutive failures; allow the administrator to unlock it early.
- Show users their dashboard, profile, security history and personal evaluation metrics.
- Let users change their graphical password after confirming the recovery password.
- Let users recover their account through an e-mailed link.
- Give administrators statistics, charts, user management, image management, login activity, failed attempts, locked accounts, analytics, audit logs and a read-only settings page.
- Teach security concepts through an awareness page and a five-question quiz.

### 2.3 User classes and characteristics

| User class | Description | Technical skill expected |
|---|---|---|
| Visitor (anonymous) | Can read the landing, about and security awareness pages, take the quiz (score not saved), register, sign in and request account recovery | Basic web browsing |
| Ordinary user | Registered account with a graphical password. Uses the user dashboard, profile, security history, evaluation, quiz (score saved) and graphical password change | Basic web browsing and mouse, touch or keyboard use |
| Administrator | Django staff or superuser account. Signs in with username and password at `/admin-dashboard/login/` and manages users, images and security monitoring | Familiar with the application and with running Django commands |
| Developer / examiner | Installs and runs the project, runs tests, inspects the database | Basic Python and command-line knowledge |

The `role` field of the user is kept in step with Django's staff flags automatically: staff or superuser accounts become `ADMIN`, all others `USER`.

### 2.4 Operating environment

- Server: any operating system that runs Python 3.11 or later (tested on Python 3.13.12, Django 5.2.20, macOS / Darwin 25.3.0).
- Database: SQLite 3 (included with Python).
- Client: a modern browser with JavaScript and Canvas support (Chrome, Edge, Firefox, Safari). Layout is responsive and also works on mobile screens.
- Python packages: `Django>=5.1,<5.3`, `cryptography>=42.0`, `Pillow>=10.0`, `python-dotenv>=1.0`, `selenium>=4.20`.
- Browser tests: Google Chrome (headless) with Selenium Manager.

### 2.5 Design and implementation constraints

- The technology stack is fixed: Django, SQLite, Bootstrap 5, Chart.js, HTML Canvas, Pillow and Fernet.
- Click points cannot be hashed, because login clicks are never identical to enrolled clicks and must be compared within a tolerance. They are therefore encrypted (reversible) with Fernet.
- The Fernet key (`GRAPHICAL_PASSWORD_ENCRYPTION_KEY`) is separate from Django's `SECRET_KEY` and is read from the environment (`.env`).
- SQLite uses the `IMMEDIATE` transaction mode with a 20-second lock timeout, so concurrent login requests for one account are processed one after the other.
- Request throttling uses Django's local-memory cache, so the counter is per server process and is cleared when the server restarts.
- The code must stay understandable for a beginner-level computer science student.

### 2.6 Assumptions and dependencies

- The person running the server has generated the `.env` file with `python manage.py generate_encryption_key --write`.
- E-mail is printed to the terminal (console back-end) in development. Real e-mail needs SMTP settings in `.env`.
- At least one active authentication image exists (created by `seed_demo` or added by an administrator); otherwise login and enrollment cannot proceed.
- Users can see the screen and use a mouse, touch screen or keyboard.

<!-- pagebreak -->

## 3. Functional requirements

Priority values: **High** = essential for the core authentication function; **Medium** = important supporting feature; **Low** = helpful but optional.

### 3.1 Module 01 – User registration

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-01 | The system shall let a visitor register an account | Full name, e-mail, username, optional mobile number, recovery password, confirmation, terms checkbox | `RegistrationForm` validates every field; the user is saved with `set_password` (PBKDF2 hash) | New `User` row; redirect to the image gallery for enrollment | High |
| FR-02 | The system shall reject duplicate e-mail addresses and usernames regardless of letter case | E-mail, username | Case-insensitive database lookups (`email__iexact`, `username__iexact`) | Field error "An account with this e-mail address already exists." or "This username is already taken." | High |
| FR-03 | The system shall validate field formats | Full name, username, mobile number, recovery password | Full name at least 3 characters; username at least 4 characters and Django username characters; mobile 10–15 digits with optional `+`; recovery password checked by Django's four password validators (minimum 8 characters, not similar to user attributes, not common, not entirely numeric); both passwords must match | Field-level error messages | High |
| FR-04 | The system shall show required-field errors when an empty form is submitted | Empty POST | The form is bound whenever the request method is POST | Required-field errors; no account created | Medium |
| FR-05 | The system shall send an e-mail verification link after registration | New user | Token from `EmailVerificationTokenGenerator`, valid 30 minutes, invalid once the e-mail is verified | E-mail (printed in the terminal in development); `REGISTRATION` audit entry | Medium |
| FR-06 | The system shall mark the e-mail address as verified when a valid link is opened | Link with `uidb64` and token | Token check; `email_verified` set to true | Success message; `EMAIL_VERIFIED` audit entry | Low |

### 3.2 Module 02 – Image gallery

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-07 | The system shall show only active authentication images during enrollment | Enrollment session | Query `AuthenticationImage` with `is_active=True` | Gallery cards with title, category and description | High |
| FR-08 | The system shall let the user filter the gallery by category | Category (Nature, Animals, Landscapes, Buildings, Abstract patterns, Flowers) | Filter on the `category` field; unknown values are ignored | Filtered gallery | Low |
| FR-09 | The system shall refuse an image that is missing or inactive | Image id in the URL or JSON | Lookup among active images only | Message "That image is not available. Please choose another one." | High |

### 3.3 Module 03 – Graphical password enrollment

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-10 | The system shall allow enrollment only inside a valid enrollment flow | Session key `gp_enrollment` (purpose: registration, recovery or change) | Flow valid for 30 minutes; a "change" flow requires the same user to be signed in | Canvas page, or redirect with "Your enrollment session has expired" | High |
| FR-11 | The system shall let the user select exactly five ordered points on the canvas | Mouse, touch or keyboard (arrow keys, Shift for faster movement, Enter to select, Backspace to undo) | Points stored in the browser as normalised (x, y) values; numbered markers and tolerance circles drawn | Progress "n / 5 points selected"; Undo last and Reset all buttons | High |
| FR-12 | The system shall require the user to confirm the points once with markers hidden | Five confirmation clicks | Step 2 of 2 · Confirm; markers hidden by default | Save graphical password button enabled when five points are clicked | High |
| FR-13 | The system shall validate the submitted points on the server | JSON `points`, `confirmation_points`, `image_id` | `parse_points`: exactly 5 points, each a finite number between 0 and 1; confirmation must match within tolerance; no two points closer than the tolerance radius | HTTP 400 with a safe message on failure | High |
| FR-14 | The system shall store the points encrypted | Valid points | JSON payload `{v, image_id, points}` encrypted with Fernet and saved in `encrypted_coordinate_data` inside a database transaction | `GraphicalCredential` row; `ENROLLMENT` audit entry; user signed in and redirected to the dashboard (registration purpose) | High |

### 3.4 Module 04 – Graphical login

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-15 | The system shall start login with a username or e-mail address | Identifier | Case-insensitive lookup; the user's own image, or a stable decoy image for unknown, inactive or not-enrolled identifiers; login challenge stored in the session | Step 2 page showing the image | High |
| FR-16 | The system shall collect five clicks without drawing markers | Clicks on the canvas | Progress dots only; Undo and Clear buttons; completion time measured in the browser | JSON request to `/graphical-verify/` | High |
| FR-17 | The system shall verify the image and the ordered points on the server | `image_id`, `points`, `duration_ms` | Decrypt stored credential; image must match; every point compared in order with the enrolled point; distance computed in true image proportions; all points always checked | Success (HTTP 200) or generic failure (HTTP 401) | High |
| FR-18 | The system shall accept clicks within the tolerance | Click positions | Accepted when distance ≤ 5 % of the image diagonal (configurable `GP_TOLERANCE_PERCENT`) | Login succeeds for small hand variations | High |
| FR-19 | The system shall create a new authenticated session on success | Successful verification | Challenge cleared; Django `login()` rotates the session key | Redirect to `/dashboard/` (or `/admin-dashboard/` for administrators) | High |
| FR-20 | The system shall expire an unused login challenge | Challenge older than 300 seconds | Challenge removed | HTTP 400 "Your login session expired. Please start again." with redirect to `/login/` | Medium |
| FR-21 | The system shall show one generic failure message | Any failed attempt | Same text for wrong image, wrong order, wrong points, unknown account | "Authentication failed. Please check your image and click sequence and try again." | High |

### 3.5 Module 05 – Account lockout and throttling

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-22 | The system shall count consecutive failed attempts per account in the database | Failed verification | `AccountLockout.failed_attempt_count` incremented inside a transaction | Updated counter | High |
| FR-23 | The system shall lock the account after 5 consecutive failures for 5 minutes | Fifth failure | `is_locked`, `locked_at`, `lockout_until`, `total_lockouts` updated; `ACCOUNT_LOCKED` audit entry and login-history event | HTTP 423 with a lock message and remaining seconds | High |
| FR-24 | The system shall reject correct points while the account is locked | Attempt during lock | Checked before verification | HTTP 423; attempt logged with reason `ACCOUNT_LOCKED` | High |
| FR-25 | The system shall unlock automatically when the lock time has passed | Next attempt after expiry | Lock fields cleared and counter reset | Normal verification | High |
| FR-26 | The system shall reset the counter after a successful login | Successful attempt | Counter set to 0 | — | High |
| FR-27 | The system shall throttle verification requests per IP address | More than 20 requests within 60 seconds | Fixed-window counter in the cache | HTTP 429 "Too many attempts from this device. Please wait a minute."; `THROTTLED` attempt logged | Medium |
| FR-28 | The system shall apply the same lockout policy to administrator login | Username and password | `attempt_admin_login` uses the same counter and lock | Lock message after 5 failures | Medium |

### 3.6 Module 06 – User dashboard

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-29 | The system shall show a security overview to a signed-in user | Signed-in user | Data from `user_dashboard_data` | Successful sign-ins, failed attempts (all time), previous successful sign-in, graphical password status and version | High |
| FR-30 | The system shall show the enrolled image, recent failures and recent security activity | Signed-in user | Queries filtered by the current user | Image title and category, last 5 failures, last 6 audit events | Medium |
| FR-31 | The system shall warn about unverified e-mail and recent failures | Account state | Checks `email_verified` and the failure counter | Banner with "Resend link" button; failure warning | Low |
| FR-32 | The system shall let the user view and update the profile | Full name, e-mail, mobile | `ProfileForm`; changing e-mail marks it unverified and sends a new link; username cannot be changed | "Profile updated successfully."; `PROFILE_UPDATED` audit entry | Medium |

### 3.7 Module 07 – Graphical password management

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-33 | The system shall require the recovery password before a change | Recovery password | Checked with `check_password`; throttled per user | Enrollment flow with purpose "change", or error "The recovery password is incorrect." plus `CONFIRM_FAILED` audit entry | High |
| FR-34 | The system shall never display the current points | — | Only the current image title is shown | "Your current points are never displayed." | High |
| FR-35 | The system shall replace the credential and increase its version | New points and confirmation | Same validation and encryption as enrollment; `credential_version` + 1 | `CREDENTIAL_CHANGED` audit entry; redirect to dashboard | High |

### 3.8 Module 08 – Login history and monitoring

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-36 | The system shall record every authentication event | Each login attempt | `LoginAttempt` with user, attempted username, time, success, event type, lockout status, safe failure reason, completion time | Database row (no coordinates) | High |
| FR-37 | The system shall show users only their own history | Signed-in user; filter All / Successful / Failed | Query always filtered by `request.user`; 15 rows per page | Security History page with sign-in attempts and account activity | High |
| FR-38 | The system shall record security-relevant actions in an audit log | Registration, enrollment, changes, recovery, profile update, logout, lock, unlock, user activation, image changes, failed confirmation | `SecurityAuditLog` row with actor, target user, event type, description | Audit log entries | Medium |

### 3.9 Module 09 – Administrator dashboard

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-39 | The system shall provide a separate administrator login | Username, password | Django `authenticate`; only active staff or superusers accepted; throttled; lockout applied | Admin dashboard, or "Invalid administrator credentials." | High |
| FR-40 | The system shall show eight live statistics and four charts | — | `admin_overview`, `daily_activity`, `registration_stats`, `image_category_distribution` | Registered, active, inactive users; active images; authentication, successful, failed attempts; currently locked accounts; charts: successful vs failed, daily activity (14 days), registrations (30 days), image category distribution | High |
| FR-41 | The system shall let administrators search, filter, activate and deactivate users | Search text, status, role; toggle button with confirmation dialog | Self-change refused; only a superuser can change another superuser | Updated status; `USER_ACTIVATED` / `USER_DEACTIVATED` audit entry | High |
| FR-42 | The system shall let administrators add, edit and remove images | Image form | Upload validation; the file of an image in use cannot be replaced; an image in use is deactivated instead of deleted | `IMAGE_ADDED`, `IMAGE_UPDATED`, `IMAGE_REMOVED` audit entries | High |
| FR-43 | The system shall list login activity and failed attempts with filters | Search, result, event type, failure reason, start and end date | Filtered, paginated queries | Tables with timestamp, usernames, event, result, safe reason, lockout, completion time | High |
| FR-44 | The system shall list locked accounts and allow unlocking | Unlock button | `admin_unlock_account` resets the lock and counter | "Account '…' has been unlocked."; `ACCOUNT_UNLOCKED` audit entry | High |
| FR-45 | The system shall show audit logs with search and event filter | Search text, event type | Filtered query, 15 per page | Audit log table | Medium |
| FR-46 | The system shall show the security configuration read-only | — | Values read from settings (from `.env`) | Settings page; no editing in the browser | Low |

### 3.10 Module 10 – Security awareness and quiz

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-47 | The system shall present a security awareness page | — | Static educational content | 8 topics and a comparison table of text and graphical passwords | Medium |
| FR-48 | The system shall offer a five-question multiple-choice quiz with instant feedback | Answer choices | Up to five active questions (seeded by a data migration) | Correct / incorrect feedback with explanation | Low |
| FR-49 | The system shall calculate the quiz score on the server | JSON `answers` to `/quiz/submit/` | Score recalculated; `QuizResult` saved only for signed-in users | Score percentage and previous results | Low |

### 3.11 Module 11 – Evaluation

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-50 | The system shall show personal evaluation metrics to each user | Optional start and end date (default last 30 days, maximum 366 days) | `evaluation_summary` filtered by the user | Login attempts, successful, failed, success rate, average completion time, lockout events, daily chart, failure reasons | Medium |
| FR-51 | The system shall show application-wide evaluation to administrators | Start and end date | `evaluation_summary` for all users | Same metrics for the whole application | Medium |
| FR-52 | The system shall explain the limitations of graphical authentication | — | Static content | Observation attacks, memorability, guessing and hot-spots | Low |

### 3.12 Module 12 – Account recovery

| ID | Description | Input | Processing | Output | Priority |
|---|---|---|---|---|---|
| FR-53 | The system shall accept a recovery request by e-mail address | Registered e-mail | Throttled; e-mail sent only if an active account exists | Same "Check your inbox" page in every case | High |
| FR-54 | The system shall issue an expiring, single-use recovery link | User | `RecoveryTokenGenerator`; valid 30 minutes; the hash includes the credential version, so the link stops working after re-enrollment | E-mail with link; `RECOVERY_REQUESTED` audit entry | High |
| FR-55 | The system shall let the user enroll a new graphical password through a valid link | Link | Valid link starts a "recovery" enrollment flow; an invalid link shows an error page (HTTP 400) | New credential (version + 1); counter reset; `RECOVERY_COMPLETED` audit entry; redirect to sign in | High |
| FR-56 | The system shall sign users out securely | POST to `/logout/` | GET is refused (HTTP 405); POST flushes the session | "You have been signed out securely."; `LOGOUT` audit entry | High |

<!-- pagebreak -->

## 4. Non-functional requirements

### 4.1 Security

| ID | Requirement |
|---|---|
| NFR-01 | Click coordinates shall never be stored in plain text, written to logs or sent back to the browser. |
| NFR-02 | Recovery and administrator passwords shall be stored only as Django PBKDF2 hashes. |
| NFR-03 | Every state-changing request shall require a valid CSRF token. |
| NFR-04 | Error messages shall not reveal which point was wrong or whether an account exists. |
| NFR-05 | Lockout state shall be stored in the database so that clearing cookies or using a new browser does not reset it. |
| NFR-06 | Secrets shall be read from environment variables and never hard-coded for production use. |

### 4.2 Performance

| ID | Requirement |
|---|---|
| NFR-07 | A verification request shall be processed in well under one second on a typical laptop with the demo data set (the whole 67-test suite, including browser tests, ran in 35.32 s). |
| NFR-08 | Frequently filtered columns (timestamps, success, event type, lock state, category) shall be indexed. |
| NFR-09 | Lists of attempts, users and logs shall be paginated (15 rows per page; 12 images per page). |

### 4.3 Usability

| ID | Requirement |
|---|---|
| NFR-10 | The interface shall be responsive and usable on desktop and mobile screens (Bootstrap 5). |
| NFR-11 | Enrollment shall show numbered markers, tolerance circles, a progress counter, and Undo / Reset buttons. |
| NFR-12 | The canvas shall be operable by keyboard (arrow keys, Shift, Enter, Backspace) and shall have an accessible label with the image's alt text. |
| NFR-13 | Destructive administrator actions (deactivate, remove) shall ask for confirmation in a dialog. |

### 4.4 Reliability

| ID | Requirement |
|---|---|
| NFR-14 | Enrollment, lockout updates and unlocks shall run inside database transactions. |
| NFR-15 | Simultaneous wrong attempts on one account shall produce exactly one lock (verified by test TC-LOCK-09 with 8 parallel threads). |
| NFR-16 | A credential that cannot be decrypted shall cause a safe failure (`CREDENTIAL_ERROR`) and shall not count towards lockout. |

### 4.5 Portability

| ID | Requirement |
|---|---|
| NFR-17 | The application shall run on Windows, macOS and Linux with Python 3.11 or later. |
| NFR-18 | The application shall need no external database server and no internet connection at run time. |

### 4.6 Maintainability

| ID | Requirement |
|---|---|
| NFR-19 | Business logic shall be placed in `services.py` modules, separate from views. |
| NFR-20 | Policy values (points, tolerance, attempts, lock minutes, throttle) shall be configurable through `.env`. |
| NFR-21 | The project shall include an automated test suite that can be run with one command. |

<!-- pagebreak -->

## 5. External interface requirements

### 5.1 User interfaces

| Page | URL | Description |
|---|---|---|
| Landing page | `/` | Introduction and Get Started / Sign in buttons |
| About | `/about/` | Project description |
| Registration | `/register/` | Account details form ("Continue to graphical password") |
| Image gallery | `/graphical-enrollment/` | "Choose your authentication image" with category filter |
| Enrollment canvas | `/graphical-enrollment/?image=<id>` | Step 1 of 2 · Create, Step 2 of 2 · Confirm |
| Login step 1 | `/login/` | "Graphical sign in" – username or e-mail |
| Login step 2 | `/graphical-login/` | "Click your 5 points in order" |
| User dashboard | `/dashboard/` | Security overview |
| Profile | `/profile/` | View and edit profile |
| Security History | `/security-history/` | Own sign-in attempts and account activity |
| Evaluation | `/evaluation/` | Personal metrics and limitations |
| Change graphical password | `/graphical-password/change/` | Recovery-password confirmation |
| Security Awareness | `/security-awareness/` | Eight topics and comparison table |
| Security Quiz | `/quiz/` | Five questions with instant feedback |
| Account recovery | `/account/recovery/` | Request a recovery link |
| Administrator pages | `/admin-dashboard/...` | Sidebar: Dashboard, Analytics, User Management, Image Management, Login Activity, Failed Attempts, Locked Accounts, Audit Logs, Settings, Django Admin |
| Error pages | — | "403 – Access denied" and 404 page |

### 5.2 Hardware interfaces

The system has no special hardware interface. The client needs a pointing device (mouse, touchpad or touch screen) or a keyboard. The server needs enough disk space for the SQLite file and the uploaded images (each image at most 5 MB).

### 5.3 Software interfaces

| Software | Use |
|---|---|
| Django 5.2 | Web framework, ORM, authentication, sessions, CSRF, admin site |
| SQLite 3 | Relational database (`db.sqlite3`) |
| cryptography (Fernet) | Encryption of click points |
| Pillow | Opening and validating uploaded images; reading width and height |
| python-dotenv | Loading `.env` |
| Bootstrap 5, Bootstrap Icons | Layout and icons (served from `static/vendor/`) |
| Chart.js | Charts on the administrator dashboard and evaluation pages |
| E-mail back-end | Console back-end by default; SMTP configurable in `.env` |
| Selenium + Google Chrome | Browser-level tests |

### 5.4 Communication interfaces

The browser and server communicate over HTTP (HTTPS when deployed with `DJANGO_DEBUG=False`, which enables secure cookies, HSTS and SSL redirect). Ordinary pages use HTML forms with POST and a CSRF token. Three endpoints exchange JSON: `/graphical-verify/`, `/graphical-enrollment/save/` and `/quiz/submit/`. The browser sends the CSRF token in the `X-CSRFToken` header.

#### 5.4.1 POST /graphical-verify/

Request body (`Content-Type: application/json`):

```json
{
  "image_id": 7,
  "points": [{"x": 0.41, "y": 0.22}, {"x": 0.63, "y": 0.35}, {"x": 0.18, "y": 0.70},
             {"x": 0.82, "y": 0.64}, {"x": 0.50, "y": 0.91}],
  "duration_ms": 9400
}
```

The values above are illustrative only. Each point may also be sent as a two-element list `[x, y]`. `duration_ms` is clamped to the range 0–600000 and is optional.

| HTTP status | When | Response body |
|---|---|---|
| 200 | Image and all five points match | `{"success": true, "redirect": "/dashboard/"}` (or `/admin-dashboard/` for an administrator) |
| 400 | No valid login challenge in the session (never started or older than 300 s) | `{"success": false, "message": "Your login session expired. Please start again.", "redirect": "/login/"}` |
| 401 | Wrong image, wrong points, wrong order, malformed or incomplete points, unknown, inactive or not-enrolled account | `{"success": false, "locked": false, "lock_seconds": 0, "message": "Authentication failed. Please check your image and click sequence and try again."}` |
| 403 | CSRF token missing or invalid (Django CSRF middleware) | Django's CSRF failure page (not JSON) |
| 423 | The account is locked, or this attempt caused the lock | `{"success": false, "locked": true, "lock_seconds": <seconds>, "message": "This account is temporarily locked because of repeated failed attempts. Please try again in about N minutes."}` |
| 429 | More than 20 verification requests from one IP address within 60 seconds | `{"success": false, "message": "Too many attempts from this device. Please wait a minute."}` |

A GET request to this URL returns HTTP 405 (Method Not Allowed).

#### 5.4.2 POST /graphical-enrollment/save/

Request body:

```json
{
  "image_id": 7,
  "points": [{"x": 0.41, "y": 0.22}, "... five points ..."],
  "confirmation_points": [{"x": 0.42, "y": 0.21}, "... five points ..."]
}
```

| HTTP status | When | Response body |
|---|---|---|
| 200 | Credential saved | `{"success": true, "redirect": "/dashboard/"}` (registration and change) or `{"success": true, "redirect": "/login/"}` (recovery) |
| 400 | Body is not valid JSON | `{"success": false, "message": "Invalid request."}` |
| 400 | Wrong number of points, values outside 0–1 or not numbers, image not available, points too close, confirmation does not match | `{"success": false, "message": "<safe explanation>"}`, for example "Exactly 5 click points are required." or "The confirmation clicks did not match your chosen points. Please try again." |
| 403 | No valid enrollment flow in the session | `{"success": false, "message": "Your enrollment session has expired. Please start again."}` |
| 403 | CSRF token missing or invalid | Django's CSRF failure page |

#### 5.4.3 POST /quiz/submit/

Request body `{"answers": {"<question id>": "A"}}`. Returns HTTP 200 with `{"success": true, "correct": n, "total": n, "score": percent, "saved": true|false}`, or HTTP 400 with `{"success": false, "message": "Invalid submission."}`.

<!-- pagebreak -->

## 6. Database requirements

- DB-01: The system shall use SQLite through the Django ORM; the database file is `db.sqlite3` (name configurable through `SQLITE_DB_NAME`).
- DB-02: The system shall contain eight application models: `User`, `AuthenticationImage`, `GraphicalCredential`, `LoginAttempt`, `AccountLockout`, `SecurityAuditLog`, `QuizQuestion` and `QuizResult`. Full field details are given in the Data Dictionary (document 05).
- DB-03: Each user shall have at most one graphical credential and at most one lockout record (one-to-one relationships).
- DB-04: An authentication image that is used by a credential shall not be deletable (`on_delete=PROTECT`).
- DB-05: Login attempts and audit entries shall be kept when a user is deleted (`on_delete=SET_NULL`).
- DB-06: Usernames, e-mail addresses and image titles shall be unique; e-mail addresses are stored in lower case.
- DB-07: A quiz result shall never have more correct answers than questions (check constraint `quiz_correct_lte_total`).
- DB-08: The five quiz questions shall be created by a data migration (`awareness/migrations/0002_seed_quiz_questions.py`).
- DB-09: Composite indexes shall exist on `User(role, is_active)`, `AuthenticationImage(is_active, category)` and `LoginAttempt(user, -timestamp)`, `(success, -timestamp)`, `(event_type, -timestamp)`.
- DB-10: No table shall contain a plain-text coordinate column.

## 7. Security requirements

| Security control | Requirement | Where it is implemented |
|---|---|---|
| Password hashing | Recovery and administrator passwords stored as PBKDF2 hashes | `RegistrationForm.save()` calls `user.set_password()` in `accounts/forms.py`; Django `AUTH_PASSWORD_VALIDATORS` in `config/settings.py` |
| Fernet encryption | Click points and image id encrypted before storage | `authentication/encryption.py` (`encrypt_points`, `decrypt_points`); key `GRAPHICAL_PASSWORD_ENCRYPTION_KEY` |
| CSRF protection | Every POST requires a CSRF token; JSON calls send `X-CSRFToken` | `CsrfViewMiddleware` in `config/settings.py`; `postJSON` in `static/js/graphical-canvas.js`; tested by TC-AUTH-15 |
| Secure sessions | HTTP-only cookie, SameSite=Lax, 1-hour lifetime, ends when the browser closes; session key rotated at login; secure cookies when DEBUG is off | `config/settings.py`; `login()` in `authentication/views.py` |
| Role-based access control | Admin pages only for active staff/superusers (others get 403); user pages require sign-in | `admin_required`, `user_required`, `anonymous_only` in `core/decorators.py`; `User.is_administrator` |
| Input validation | Exactly 5 finite points between 0 and 1; form field validation | `parse_points` in `authentication/validators.py`; `accounts/forms.py`; `IdentifierForm` |
| Upload validation | Real JPEG, PNG or WEBP checked by Pillow; minimum 400×300 px; corrupted files rejected | `validate_authentication_image` in `gallery/validators.py` |
| Size limits | Images at most 5 MB; request bodies at most 6 MB | `AUTH_IMAGE_MAX_UPLOAD_MB`, `DATA_UPLOAD_MAX_MEMORY_SIZE`, `FILE_UPLOAD_MAX_MEMORY_SIZE` in `config/settings.py` |
| Attempt tracking | Every attempt stored with a safe reason | `record_login_attempt` in `security/services.py`; `LoginAttempt` model |
| Account lockout | 5 consecutive failures → 5-minute database-stored lock; admin unlock | `register_failed_attempt`, `get_lockout_for_update`, `admin_unlock_account` in `security/services.py` |
| Throttling | 20 requests per 60 s per IP for verification; also admin login, recovery, recovery-password confirmation and resend-verification scopes | `is_throttled` in `security/services.py`; called in `authentication/views.py`, `accounts/views.py`, `dashboard/views.py` |
| Generic errors | One failure message; decoy image for unknown accounts; identical recovery response | `GENERIC_FAILURE`, `decoy_image_for` in `authentication/services.py`; `recovery_request` in `accounts/views.py` |
| Timing-safe comparison | All five points are always checked, so response time does not reveal which point was wrong | `sequences_match` in `authentication/services.py` |
| Secret management | `DJANGO_SECRET_KEY` and Fernet key in `.env`; server refuses to start without `SECRET_KEY` when DEBUG is off | `config/settings.py`; `generate_encryption_key` command |
| No coordinates in logs | Logging and `LoginAttempt` never receive coordinates; the Django admin excludes the encrypted field | `LOGGING` comment in `config/settings.py`; `security/services.py`; `authentication/admin.py`; tested by TC-AUTH-03 and TC-AUTH-12 |
| Direct URL protection | No user id in user-history URLs; queries filtered by `request.user`; admin URLs return 403 to users | `security/views.py`; `core/decorators.py`; tested by TC-AUTHZ-01 to TC-AUTHZ-03 |
| Secure logout | POST-only logout that flushes the session | `logout_view` in `authentication/views.py`; tested by TC-AUTH-14 |
| Expiring recovery tokens | 30-minute, single-use links bound to the credential version | `RecoveryTokenGenerator` in `accounts/tokens.py`; `PASSWORD_RESET_TIMEOUT` in settings |
| Database transactions | Login verification, enrollment, admin unlock and admin login run in `transaction.atomic()`; SQLite `IMMEDIATE` mode | `authentication/services.py`, `security/services.py`, `dashboard/services.py`, `DATABASES` in `config/settings.py` |
| Clickjacking and headers | `X-Frame-Options: DENY`, `nosniff`, same-origin referrer policy | `config/settings.py` |

## 8. Constraints

- The project uses SQLite, which is suitable for a single server with modest traffic but not for many simultaneous writers.
- The throttle counter lives in local process memory and is reset when the server restarts; it is not shared between several server processes.
- Fernet encryption is reversible; anyone who obtains both the database and the encryption key can recover the click points.
- Losing or changing the encryption key makes every stored graphical password unreadable; all users must then re-enroll through account recovery.
- Account recovery depends on e-mail. In development e-mails are only printed to the terminal.
- Graphical passwords remain vulnerable to shoulder-surfing and to "hot-spot" guessing.
- The system has not undergone load testing, a formal usability study or a penetration test.

## 9. Assumptions

- Users remember both their image and the order of their five points.
- Users keep their recovery password and their registered e-mail account private.
- The administrator keeps the `.env` file private and backs up both `db.sqlite3` and the encryption key.
- The demo data created by `seed_demo` is synthetic and used only for local demonstration; demo credentials are documented in `README.md` for development only.
- The application is accessed through a modern browser with JavaScript enabled.

<!-- pagebreak -->

## Appendix A. Route table

| Method | URL | View (app) | Access | Purpose |
|---|---|---|---|---|
| GET | `/` | `core.home` | Public | Landing page |
| GET | `/about/` | `core.about` | Public | About page |
| GET, POST | `/register/` | `accounts.register` | Anonymous only | Registration |
| GET, POST | `/profile/` | `accounts.profile` | Signed-in user | View and edit profile |
| POST | `/account/verify-email/resend/` | `accounts.resend_verification` | Signed-in user | Resend verification e-mail |
| GET | `/account/verify-email/<uidb64>/<token>/` | `accounts.verify_email` | Link holder | Verify e-mail address |
| GET, POST | `/account/recovery/` | `accounts.recovery_request` | Public | Request recovery link |
| GET | `/account/recovery/sent/` | `accounts.recovery_sent` | Public | "Check your inbox" page |
| GET | `/account/recovery/<uidb64>/<token>/` | `accounts.recovery_confirm` | Link holder | Start recovery enrollment |
| GET, POST | `/login/` | `authentication.login_start` | Anonymous only | Login step 1 (identifier) |
| GET | `/graphical-login/` | `authentication.graphical_login` | Anonymous with challenge | Login step 2 (image) |
| POST (JSON) | `/graphical-verify/` | `authentication.graphical_verify` | Holder of login challenge | Verify click points |
| GET | `/graphical-enrollment/` | `authentication.enroll` | Valid enrollment flow | Gallery and canvas |
| POST (JSON) | `/graphical-enrollment/save/` | `authentication.enroll_save` | Valid enrollment flow | Save credential |
| GET, POST | `/graphical-password/change/` | `authentication.change_password` | Signed-in user | Confirm recovery password |
| POST | `/logout/` | `authentication.logout_view` | Any | Secure logout |
| GET | `/security-history/` | `security.security_history` | Signed-in user | Own login history |
| GET | `/evaluation/` | `security.evaluation` | Signed-in user | Personal evaluation |
| GET | `/dashboard/` | `dashboard.home` | Signed-in user | User dashboard |
| GET, POST | `/admin-dashboard/login/` | `dashboard.admin_login` | Anonymous only | Administrator login |
| GET | `/admin-dashboard/` | `dashboard.admin_home` | Administrator | Statistics and charts |
| GET | `/admin-dashboard/users/` | `dashboard.admin_users` | Administrator | User management |
| POST | `/admin-dashboard/users/<id>/toggle/` | `dashboard.admin_user_toggle` | Administrator | Activate / deactivate |
| GET | `/admin-dashboard/images/` | `dashboard.admin_images` | Administrator | Image management |
| GET, POST | `/admin-dashboard/images/add/` | `dashboard.admin_image_form` | Administrator | Add image |
| GET, POST | `/admin-dashboard/images/<id>/edit/` | `dashboard.admin_image_form` | Administrator | Edit image |
| POST | `/admin-dashboard/images/<id>/delete/` | `dashboard.admin_image_delete` | Administrator | Remove or deactivate image |
| GET | `/admin-dashboard/login-activity/` | `dashboard.admin_login_activity` | Administrator | All login activity |
| GET | `/admin-dashboard/failed-attempts/` | `dashboard.admin_failed_attempts` | Administrator | Failed attempts |
| GET | `/admin-dashboard/locked-accounts/` | `dashboard.admin_locked_accounts` | Administrator | Locked accounts |
| POST | `/admin-dashboard/locked-accounts/<id>/unlock/` | `dashboard.admin_unlock` | Administrator | Unlock account |
| GET | `/admin-dashboard/analytics/` | `dashboard.admin_analytics` | Administrator | Application evaluation |
| GET | `/admin-dashboard/audit-logs/` | `dashboard.admin_audit_logs` | Administrator | Audit logs |
| GET | `/admin-dashboard/settings/` | `dashboard.admin_settings` | Administrator | Read-only settings |
| GET | `/security-awareness/` | `awareness.security_awareness` | Public | Awareness page |
| GET | `/quiz/` | `awareness.quiz` | Public | Quiz |
| POST (JSON) | `/quiz/submit/` | `awareness.quiz_submit` | Public | Score quiz |
| GET, POST | `/django-admin/` | Django admin site | Staff | Low-level data maintenance |
