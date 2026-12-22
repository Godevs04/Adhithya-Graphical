# DEVELOPMENT PLAN

## Architecture decisions
* **Custom user model** `accounts.User` (extends `AbstractUser`) created before the first migration.
* **Apps**
  * `core` – public pages (landing, about), shared helpers (context processor, decorators).
  * `accounts` – user model, registration, profile, e-mail verification, account recovery.
  * `gallery` – `AuthenticationImage` model and upload validation (replaces the illustrative `properties` app).
  * `authentication` – `GraphicalCredential`, Fernet encryption, verification algorithm, enrollment & login views.
  * `security` – `LoginAttempt`, `AccountLockout`, `SecurityAuditLog`, lockout service, throttling, history, evaluation.
  * `dashboard` – user dashboard and the custom administrator dashboard.
  * `awareness` – security awareness page, `QuizQuestion`, `QuizResult`.
* **Business logic in `services.py`** files; views stay thin.
* **Verification** – distance between submitted and stored point measured in real image proportions,
  divided by the image diagonal; every point is checked (no early exit), order matters.
* **Unknown identifiers** receive a deterministic decoy image so the login page does not reveal whether
  an account exists.
* **Recovery** – custom token generator whose hash includes the credential version, so a link becomes
  invalid after the credential is replaced; tokens expire after 30 minutes.

## Phases
1. Requirement analysis – this file, REQUIREMENTS.md, MODULE_CHECKLIST.md.
2. Project setup – settings, `.env`, static/media, vendor assets.
3. Database – models, migrations, Django admin, `seed_demo` command, sample images.
4. Authentication – registration, gallery, enrollment, encryption, login, tolerance, lockout, sessions.
5. Dashboards – user dashboard, admin dashboard, image management, history, analytics, awareness.
6. UI – templates, CSS theme, canvas widget, responsive navigation.
7. Testing – unit/integration tests, Selenium tests, generated test report.
8. Documentation – Markdown sources + DOCX, Mermaid diagrams rendered to PNG, screenshots.
9. Presentation – review & final PPTX, viva Q&A, demonstration script.
10. Final verification – fresh install from README, `FINAL_SUBMISSION/` assembly.
