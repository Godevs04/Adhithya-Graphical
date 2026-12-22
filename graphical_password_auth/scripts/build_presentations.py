"""
Build the two PowerPoint decks from real screenshots, diagrams and test results.

    pip install -r requirements-docs.txt
    python scripts/build_presentations.py

Output: documentation/presentations/review_presentation.pptx and final_viva.pptx
Slide text is kept in this file (the "source content") so it can be edited and rebuilt.
"""

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "documentation"
SHOTS = DOCS / "screenshots"
DIAG = DOCS / "diagrams"
OUT = DOCS / "presentations"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x25, 0x63, 0xEB)
SKY = RGBColor(0x60, 0xA5, 0xFA)
SLATE = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
TITLE = "Graphical Password Authentication System"
SUBTITLE = "with Secure Click-Point Verification and Login Activity Monitoring"
W, H = Inches(13.333), Inches(7.5)


def test_summary():
    data = json.loads((DOCS / "testing" / "test_results.json").read_text())
    summary = data["summary"]
    groups = {}
    for r in data["results"]:
        prefix = r["id"].rsplit("-", 1)[0]
        g = groups.setdefault(prefix, [0, 0])
        g[0] += 1
        g[1] += r["status"] == "PASS"
    return summary, groups


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self.blank = self.prs.slide_layouts[6]
        self.count = 0

    # ---------- primitives ----------
    def rect(self, slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
        s = slide.shapes.add_shape(shape, x, y, w, h)
        s.fill.solid()
        s.fill.fore_color.rgb = color
        s.line.fill.background()
        s.shadow.inherit = False
        return s

    def text(self, slide, x, y, w, h, text, size=18, color=NAVY, bold=False, align=PP_ALIGN.LEFT):
        box = slide.shapes.add_textbox(x, y, w, h)
        tf = box.text_frame
        tf.word_wrap = True
        lines = text if isinstance(text, list) else [text]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            run = p.add_run()
            run.text = line
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
            run.font.name = "Calibri"
        return box

    def bullets(self, slide, x, y, w, h, items, size=20, color=NAVY):
        box = slide.shapes.add_textbox(x, y, w, h)
        tf = box.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            dot = p.add_run()
            dot.text = "■  "
            dot.font.size = Pt(size - 8)
            dot.font.color.rgb = BLUE
            run = p.add_run()
            run.text = item
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.name = "Calibri"
        return box

    def picture(self, slide, path, x, y, max_w, max_h, border=True):
        with Image.open(path) as img:
            iw, ih = img.size
        scale = min(max_w / iw, max_h / ih)
        w, h = int(iw * scale), int(ih * scale)
        left, top = x + (max_w - w) // 2, y + (max_h - h) // 2
        if border:
            frame = self.rect(
                slide, left - Emu(25400), top - Emu(25400), w + Emu(50800), h + Emu(50800), RGBColor(0xE2, 0xE8, 0xF0)
            )
            frame.shadow.inherit = False
        slide.shapes.add_picture(str(path), left, top, w, h)

    def notes(self, slide, text):
        slide.notes_slide.notes_text_frame.text = text

    # ---------- slide templates ----------
    def content_slide(self, title, eyebrow=""):
        self.count += 1
        slide = self.prs.slides.add_slide(self.blank)
        self.rect(slide, 0, 0, W, H, LIGHT)
        self.rect(slide, 0, 0, W, Inches(1.15), NAVY)
        self.rect(slide, 0, Inches(1.15), W, Inches(0.06), BLUE)
        if eyebrow:
            self.text(slide, Inches(0.6), Inches(0.12), Inches(9), Inches(0.35), eyebrow.upper(), 11, SKY, True)
        self.text(slide, Inches(0.6), Inches(0.38), Inches(11.5), Inches(0.7), title, 30, WHITE, True)
        self.text(slide, Inches(0.6), H - Inches(0.45), Inches(9), Inches(0.3), f"{TITLE} · GraphiPass", 10, SLATE)
        self.text(
            slide,
            W - Inches(1.3),
            H - Inches(0.45),
            Inches(0.8),
            Inches(0.3),
            str(self.count),
            10,
            SLATE,
            align=PP_ALIGN.RIGHT,
        )
        return slide

    def title_slide(self, kind):
        self.count += 1
        slide = self.prs.slides.add_slide(self.blank)
        self.rect(slide, 0, 0, W, H, NAVY)
        self.rect(slide, 0, H - Inches(0.25), W, Inches(0.25), BLUE)
        hero = SHOTS / "07_enrollment_five_points.png"
        if hero.exists():
            self.picture(slide, hero, Inches(7.4), Inches(1.4), Inches(5.4), Inches(4.4))
        self.text(slide, Inches(0.7), Inches(0.8), Inches(6.5), Inches(0.4), kind.upper(), 14, SKY, True)
        self.text(slide, Inches(0.7), Inches(1.4), Inches(6.5), Inches(2.2), TITLE, 40, WHITE, True)
        self.text(slide, Inches(0.7), Inches(3.45), Inches(6.4), Inches(1.0), SUBTITLE, 20, RGBColor(0xCB, 0xD5, 0xE1))
        self.text(
            slide,
            Inches(0.7),
            Inches(4.9),
            Inches(6.4),
            Inches(1.6),
            [
                "Presented by: [Student Name] · [Register Number]",
                "Guide: [Guide Name]",
                "[Department] · [College Name] · [Month Year]",
            ],
            15,
            RGBColor(0x94, 0xA3, 0xB8),
        )
        return slide

    def card_grid(self, slide, items, cols, top, card_h, size=15):
        margin, gap = Inches(0.6), Inches(0.25)
        card_w = int((W - 2 * margin - gap * (cols - 1)) / cols)
        for i, (head, body) in enumerate(items):
            r, c = divmod(i, cols)
            x = margin + c * (card_w + gap)
            y = top + r * (card_h + gap)
            card = self.rect(slide, x, y, card_w, card_h, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE)
            card.adjustments[0] = 0.08
            card.line.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
            self.rect(slide, x, y + Inches(0.18), Inches(0.08), card_h - Inches(0.36), BLUE)
            self.text(
                slide,
                x + Inches(0.25),
                y + Inches(0.12),
                card_w - Inches(0.4),
                Inches(0.45),
                head,
                size + 2,
                NAVY,
                True,
            )
            self.text(
                slide,
                x + Inches(0.25),
                y + Inches(0.55),
                card_w - Inches(0.4),
                card_h - Inches(0.6),
                body,
                size - 2,
                SLATE,
            )

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / name
        self.prs.save(path)
        print(f"  {path.relative_to(ROOT)} ({self.count} slides)")


# ---------------------------------------------------------------------------
# Shared slides
# ---------------------------------------------------------------------------
def s_intro(d):
    s = d.content_slide("Introduction", "Background")
    d.bullets(
        s,
        Inches(0.7),
        Inches(1.6),
        Inches(6.6),
        Inches(5),
        [
            "Authentication proves who a user is before granting access.",
            "Text passwords are everywhere, but people pick weak ones and reuse them.",
            "Psychology research shows pictures are often easier to recognise and recall than text.",
            "A click-based graphical password: remember an ordered set of points on an image.",
        ],
    )
    d.picture(s, SHOTS / "01_landing_page.png", Inches(7.6), Inches(1.6), Inches(5.1), Inches(5.2))
    d.notes(
        s,
        "Introduce authentication, the weaknesses of text passwords and the idea of "
        "click-based graphical passwords (PassPoints-style).",
    )


def s_problem(d):
    s = d.content_slide("Problem Statement", "Why this project")
    d.card_grid(
        s,
        [
            ("Weak passwords", "Users choose short, predictable passwords that dictionary attacks guess quickly."),
            ("Password reuse", "The same password on many sites means one leak exposes several accounts."),
            ("Memorability", "Strong random passwords are hard to remember, so users write them down."),
            ("Unlimited guessing", "Without lockout and monitoring, attackers can try passwords repeatedly."),
        ],
        2,
        Inches(1.7),
        Inches(2.3),
        17,
    )
    d.notes(s, "Explain the four problems; our system targets memorability and guessing, and adds monitoring.")


def s_existing(d):
    s = d.content_slide("Existing System", "Analysis")
    d.bullets(
        s,
        Inches(0.7),
        Inches(1.6),
        Inches(12),
        Inches(5),
        [
            "Username + text password stored as a salted hash.",
            "Login form returns success or failure; often no visible activity history for the user.",
            "Many simple systems have no lockout, so online guessing is unlimited.",
            "Recovery often relies on security questions or e-mailing a new password.",
            "Administrators have little insight into failed attempts or locked accounts.",
        ],
        22,
    )


def s_limitations(d):
    s = d.content_slide("Limitations of the Existing System", "Analysis")
    d.card_grid(
        s,
        [
            ("Dictionary attacks", "Common words and leaked passwords are tried first and succeed often."),
            ("Brute force", "No attempt limit lets automated tools keep guessing."),
            ("Poor usability", "Complex password rules frustrate users and encourage reuse."),
            ("No monitoring", "Suspicious failures go unnoticed by users and administrators."),
            ("Weak recovery", "Guessable security questions or plaintext e-mailed passwords."),
            ("Enumeration", "Different error messages reveal which usernames exist."),
        ],
        3,
        Inches(1.6),
        Inches(2.4),
        15,
    )


def s_proposed(d):
    s = d.content_slide("Proposed System", "Solution")
    d.bullets(
        s,
        Inches(0.7),
        Inches(1.55),
        Inches(6.3),
        Inches(5.3),
        [
            "Choose an image and click 5 points in order (HTML Canvas).",
            "Points stored as normalised (0–1) coordinates, encrypted with Fernet.",
            "Login: same image, same order, each click within 5 % of the image diagonal.",
            "5 consecutive failures → 5-minute lock; throttling per device.",
            "Login history, audit logs, admin dashboard with live charts.",
            "Secure e-mail recovery, awareness module and quiz.",
        ],
        19,
    )
    d.picture(s, SHOTS / "07_enrollment_five_points.png", Inches(7.2), Inches(1.6), Inches(5.6), Inches(5.2))
    d.notes(s, "Show the enrollment canvas: numbered markers show order, shaded circles show tolerance.")


def s_objectives(d):
    s = d.content_slide("Objectives", "Goals")
    items = [
        ("1. Graphical authentication", "Image-based click-point enrollment and ordered verification."),
        ("2. Configurable tolerance", "Accept small differences using a % of the image diagonal."),
        ("3. Credential protection", "Fernet encryption; key kept outside the database."),
        ("4. Lockout & throttling", "Stop repeated unauthorised attempts."),
        ("5. Monitoring & analytics", "Record every attempt; admin dashboard with charts."),
        ("6. Awareness & evaluation", "Educate users; measure success rate and completion time."),
    ]
    d.card_grid(s, items, 3, Inches(1.6), Inches(2.4), 15)


def s_stack(d):
    s = d.content_slide("Technology Stack", "Tools")
    d.card_grid(
        s,
        [
            ("Frontend", "HTML5, CSS3, Bootstrap 5, JavaScript ES6, Canvas API, Chart.js, Bootstrap Icons"),
            ("Backend", "Python 3.11+ and Django 5.2 (MVT, ORM, sessions, CSRF, auth)"),
            ("Database", "SQLite – file-based, zero configuration"),
            ("Security", "cryptography (Fernet), PBKDF2 password hashing, Django tokens"),
            ("Images", "Pillow – validates format, size and dimensions"),
            ("Testing", "Django TestCase, unittest, Selenium with headless Chrome"),
        ],
        3,
        Inches(1.6),
        Inches(2.4),
        15,
    )


def s_architecture(d):
    s = d.content_slide("System Architecture", "Design")
    d.picture(
        s,
        DIAG / "architecture" / "system_architecture.png",
        Inches(0.5),
        Inches(1.45),
        Inches(8.2),
        Inches(5.6),
        border=False,
    )
    d.bullets(
        s,
        Inches(8.9),
        Inches(1.7),
        Inches(4.0),
        Inches(5),
        [
            "Three tiers: browser, Django, data.",
            "Middleware: security headers, sessions, CSRF, authentication.",
            "Views stay thin; rules live in services.py.",
            "Secrets in .env, never in Git.",
        ],
        17,
    )


def s_dfd(d):
    s = d.content_slide("Data Flow Diagram", "Design")
    d.picture(s, DIAG / "dfd" / "dfd_level0.png", Inches(0.5), Inches(1.45), Inches(7.4), Inches(5.6), border=False)
    d.picture(s, DIAG / "dfd" / "context_diagram.png", Inches(8.1), Inches(1.6), Inches(4.8), Inches(2.6), border=False)
    d.text(
        s,
        Inches(8.1),
        Inches(4.4),
        Inches(4.8),
        Inches(2.4),
        [
            "Left: DFD Level 0 – five processes, six data stores.",
            "Top right: context diagram – user, administrator, e-mail service.",
            "Level 1 and Level 2 diagrams are in the report.",
        ],
        15,
        SLATE,
    )


def s_uml(d):
    s = d.content_slide("UML and Database Design", "Design")
    d.picture(s, DIAG / "er" / "er_diagram.png", Inches(0.4), Inches(1.45), Inches(7.6), Inches(5.6), border=False)
    d.bullets(
        s,
        Inches(8.3),
        Inches(1.6),
        Inches(4.6),
        Inches(5.4),
        [
            "8 models: User, AuthenticationImage, GraphicalCredential, LoginAttempt, "
            "AccountLockout, SecurityAuditLog, QuizQuestion, QuizResult.",
            "User 1 – 0..1 GraphicalCredential (one-to-one).",
            "No plaintext coordinate field – only an encrypted token.",
            "Indexes on timestamps and status fields for fast dashboards.",
        ],
        15,
    )


def s_modules(d):
    s = d.content_slide("Major Application Modules", "Implementation")
    mods = [
        ("Registration", "Validation, hashed recovery password"),
        ("Image gallery", "6 categories, upload checks"),
        ("Enrollment", "Canvas, 5 points, confirm"),
        ("Graphical login", "Hidden markers, decoy image"),
        ("Verification", "Order + 5 % tolerance"),
        ("Lockout", "5 failures → 5 min, admin unlock"),
        ("User dashboard", "Status, history, activity"),
        ("Password change", "Recovery password + re-enroll"),
        ("Admin dashboard", "8 stats, 4 charts"),
        ("Monitoring", "Login history, audit logs"),
        ("Awareness & quiz", "8 topics, 5 questions"),
        ("Recovery", "Expiring single-use link"),
    ]
    d.card_grid(s, mods, 4, Inches(1.5), Inches(1.6), 13)


def s_screens(d):
    s = d.content_slide("Application Screenshots", "Results")
    shots = [
        ("09_user_dashboard_first_login.png", "User dashboard"),
        ("12_login_failed.png", "Failed login – generic message"),
        ("19_account_locked.png", "Account lockout"),
        ("22_admin_dashboard.png", "Administrator dashboard"),
    ]
    for i, (file, label) in enumerate(shots):
        x = Inches(0.55) + (i % 2) * Inches(6.25)
        y = Inches(1.45) + (i // 2) * Inches(2.95)
        d.picture(s, SHOTS / file, x, y, Inches(6.0), Inches(2.45))
        d.text(s, x, y + Inches(2.47), Inches(6.0), Inches(0.35), label, 12, SLATE, align=PP_ALIGN.CENTER)


def s_testing(d):
    summary, groups = test_summary()
    s = d.content_slide("Testing and Results", "Verification")
    d.rect(s, Inches(0.6), Inches(1.6), Inches(3.6), Inches(2.3), WHITE, MSO_SHAPE.ROUNDED_RECTANGLE)
    d.text(
        s,
        Inches(0.6),
        Inches(1.75),
        Inches(3.6),
        Inches(1.1),
        f"{summary['passed']}/{summary['total']}",
        54,
        GREEN,
        True,
        PP_ALIGN.CENTER,
    )
    d.text(
        s,
        Inches(0.6),
        Inches(2.95),
        Inches(3.6),
        Inches(0.8),
        ["automated tests passed", f"run {summary['run_at']}"],
        14,
        SLATE,
        align=PP_ALIGN.CENTER,
    )
    names = {
        "TC-REG": "Registration",
        "TC-PRO": "Profile / e-mail",
        "TC-REC": "Recovery",
        "TC-IMG": "Image gallery",
        "TC-ENR": "Enrollment & encryption",
        "TC-TOL": "Tolerance algorithm",
        "TC-AUTH": "Graphical login",
        "TC-LOCK": "Lockout & throttling",
        "TC-AUTHZ": "Authorization",
        "TC-ANA": "Analytics",
        "TC-QUIZ": "Quiz",
        "TC-UI": "Selenium UI",
    }
    rows = [(names.get(k, k), v) for k, v in sorted(groups.items())]
    table = s.shapes.add_table(
        len(rows) + 1, 3, Inches(4.6), Inches(1.5), Inches(8.1), Inches(0.33 * (len(rows) + 1))
    ).table
    for c, head in enumerate(["Test group", "Tests", "Passed"]):
        table.cell(0, c).text = head
    for r, (name, (total, passed)) in enumerate(rows, start=1):
        for c, val in enumerate([name, str(total), str(passed)]):
            table.cell(r, c).text = val
    for r in range(len(rows) + 1):
        for c in range(3):
            for p in table.cell(r, c).text_frame.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(12)
    d.bullets(
        s,
        Inches(0.6),
        Inches(4.3),
        Inches(3.8),
        Inches(2.6),
        [
            "Unit + integration: Django TestCase",
            "Concurrency test for lockout",
            "Browser tests: Selenium",
        ],
        14,
    )
    d.notes(s, "All numbers come from scripts/run_tests_report.py, which runs the real test suite.")


def s_conclusion(d):
    s = d.content_slide("Conclusion and Future Enhancement", "Summary")
    d.text(s, Inches(0.7), Inches(1.5), Inches(5.8), Inches(0.5), "Conclusion", 22, BLUE, True)
    d.bullets(
        s,
        Inches(0.7),
        Inches(2.1),
        Inches(5.9),
        Inches(4.8),
        [
            "Working click-point graphical authentication with server-side verification.",
            "Encrypted credentials, lockout, throttling and monitoring implemented and tested.",
            "Limitations remain: shoulder-surfing, hot-spot guessing, memorability.",
            "Educational implementation – not certified production software.",
        ],
        17,
    )
    d.text(s, Inches(7.0), Inches(1.5), Inches(5.8), Inches(0.5), "Future enhancements", 22, BLUE, True)
    d.bullets(
        s,
        Inches(7.0),
        Inches(2.1),
        Inches(5.9),
        Inches(4.8),
        [
            "Cued click points (one point per image) to reduce hot-spots.",
            "Shoulder-surfing resistant schemes and two-factor authentication.",
            "Formal user study of memorability and login time.",
            "PostgreSQL + Redis for multi-server deployment.",
        ],
        17,
    )


def build_final():
    d = Deck()
    d.title_slide("Final project viva")
    for fn in (
        s_intro,
        s_problem,
        s_existing,
        s_limitations,
        s_proposed,
        s_objectives,
        s_stack,
        s_architecture,
        s_dfd,
        s_uml,
        s_modules,
        s_screens,
        s_testing,
        s_conclusion,
    ):
        fn(d)
    d.save("final_viva.pptx")


def build_review():
    d = Deck()
    d.title_slide("Project review")
    s_intro(d)
    s_problem(d)
    s_proposed(d)
    s_objectives(d)
    s_stack(d)
    s_architecture(d)
    s_modules(d)
    s = d.content_slide("Implementation Status", "Progress")
    d.card_grid(
        s,
        [
            ("Completed", "All 12 modules, admin dashboard, analytics, awareness quiz."),
            ("Verified", "Automated tests and Selenium browser tests passing."),
            ("Documentation", "Report, SRS, diagrams, manuals, testing report."),
            ("Next", "Viva preparation, final demonstration rehearsal."),
        ],
        2,
        Inches(1.7),
        Inches(2.3),
        17,
    )
    s_screens(d)
    s_testing(d)
    d.save("review_presentation.pptx")


if __name__ == "__main__":
    build_review()
    build_final()
