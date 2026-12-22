"""
Capture real application screenshots for the documentation and presentation.

Usage (with the development server running on 127.0.0.1:8000 and demo data seeded):
    python scripts/capture_screenshots.py [--out documentation/screenshots]

The script drives the real user interface with Selenium + headless Chrome:
it registers a user, enrolls a graphical password by clicking on the canvas,
signs in, demonstrates a failed attempt and a lockout, then visits the
administrator pages.
"""

import argparse
import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from selenium import webdriver  # noqa: E402
from selenium.webdriver.common.action_chains import ActionChains  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402

from accounts.models import User  # noqa: E402
from security.models import AccountLockout  # noqa: E402

BASE_URL = "http://127.0.0.1:8000"
STUDENT = {"username": "student.demo", "email": "student.demo@example.com", "full_name": "Demo Student"}
STUDENT_POINTS = [(0.20, 0.25), (0.45, 0.70), (0.62, 0.30), (0.85, 0.55), (0.30, 0.85)]
CANAL_POINTS = [(0.477, 0.138), (0.336, 0.588), (0.350, 0.800), (0.510, 0.610), (0.900, 0.475)]


class Shooter:
    def __init__(self, out_dir, width=1440, height=900):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument(f"--window-size={width},{height}")
        options.add_argument("--hide-scrollbars")
        options.add_argument("--force-device-scale-factor=1")
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.width, self.height = width, height
        self.mobile = False

    def go(self, path):
        self.driver.get(BASE_URL + path)
        time.sleep(0.4)

    def _set_viewport_height(self, height):
        """Resize so the *visible page area* is `height` px (the window frame is added on top)."""
        if self.mobile:
            # Real phone-sized viewport (Chrome windows cannot be narrower than 500 px).
            self.driver.execute_cdp_cmd(
                "Emulation.setDeviceMetricsOverride",
                {"width": self.width, "height": int(height), "deviceScaleFactor": 2, "mobile": True},
            )
            return
        frame = self.driver.execute_script("return window.outerHeight - window.innerHeight")
        self.driver.set_window_size(self.width, int(height) + max(frame, 0))

    def use_mobile(self, width=390, height=844):
        self.mobile = True
        self.width, self.height = width, height
        self._set_viewport_height(height)

    def _page_height(self):
        return self.driver.execute_script("return document.documentElement.scrollHeight")

    def shot(self, name, full_page=True):
        """Save a screenshot that always starts at the top of the page.

        full_page=True  – the whole page including the footer.
        full_page=False – from the top down to the canvas toolbar (canvas pages) or one screen.
        """
        time.sleep(0.6)
        self.driver.execute_script("window.scrollTo(0, 0)")
        if full_page:
            target = self._page_height()
        else:
            toolbar_bottom = self.driver.execute_script(
                "const t = document.querySelector('.canvas-toolbar');"
                "return t ? t.getBoundingClientRect().bottom + window.scrollY + 28 : null;"
            )
            target = toolbar_bottom or self.height
        self._set_viewport_height(min(max(target, 500), 4200))
        time.sleep(1.3)  # let scroll-reveal, counters and chart animations finish
        if full_page and self._page_height() != target:
            self._set_viewport_height(min(self._page_height(), 4200))
            time.sleep(0.5)
        self.driver.execute_script("window.scrollTo(0, 0)")
        self.driver.save_screenshot(str(self.out / f"{name}.png"))
        self._set_viewport_height(self.height)
        print("  saved", name)

    def fill(self, field_id, value):
        el = self.driver.find_element(By.ID, field_id)
        el.clear()
        el.send_keys(value)

    def click_points(self, points):
        canvas = self.wait.until(EC.presence_of_element_located((By.ID, "gp-canvas")))
        self.wait.until(lambda d: d.execute_script("return document.querySelector('.gp-loading') === null"))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", canvas)
        time.sleep(0.3)
        w, h = canvas.size["width"], canvas.size["height"]
        for x, y in points:
            # Selenium offsets are measured from the element centre.
            ActionChains(self.driver).move_to_element_with_offset(
                canvas, int(x * w - w / 2), int(y * h - h / 2)
            ).click().perform()
            time.sleep(0.15)

    def click(self, element_id):
        el = self.wait.until(EC.element_to_be_clickable((By.ID, element_id)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", el)
        el.click()

    def press(self, by, selector):
        """Scroll an element into view and click it with JavaScript (avoids overlay issues)."""
        el = self.wait.until(EC.presence_of_element_located((by, selector)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", el)

    def logout(self):
        self.driver.delete_all_cookies()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(BASE_DIR / "documentation" / "screenshots"))
    args = parser.parse_args()

    User.objects.filter(username=STUDENT["username"]).delete()
    AccountLockout.objects.update(failed_attempt_count=0, is_locked=False, locked_at=None, lockout_until=None)

    s = Shooter(args.out)
    d = s.driver
    try:
        print("Public pages")
        s.go("/")
        s.shot("01_landing_page")
        s.go("/about/")
        s.shot("02_about_page")
        s.go("/security-awareness/")
        s.shot("03_security_awareness")

        print("Registration")
        s.go("/register/")
        s.fill("id_full_name", STUDENT["full_name"])
        s.fill("id_username", STUDENT["username"])
        s.fill("id_email", STUDENT["email"])
        s.fill("id_mobile_number", "+919800000099")
        s.fill("id_recovery_password", "Canal#Sunrise47")
        s.fill("id_recovery_password_confirm", "Canal#Sunrise47")
        s.press(By.ID, "id_accept_terms")
        s.shot("04_registration_page")
        s.press(By.CSS_SELECTOR, "#register-form button[type=submit]")

        print("Enrollment")
        s.wait.until(EC.url_contains("/graphical-enrollment/"))
        s.shot("05_image_gallery")
        s.press(By.XPATH, "//article[.//h2[text()='Hilltop Castle']]//a")
        s.click_points(STUDENT_POINTS[:3])
        s.shot("06_enrollment_progress", full_page=False)
        s.click_points(STUDENT_POINTS[3:])
        s.shot("07_enrollment_five_points", full_page=False)
        s.click("btn-next")
        s.click_points(STUDENT_POINTS)
        s.shot("08_enrollment_confirm", full_page=False)
        s.click("btn-save")
        s.wait.until(EC.url_contains("/dashboard/"))
        s.shot("09_user_dashboard_first_login")

        print("Login")
        s.logout()
        s.go("/login/")
        s.fill("id_identifier", STUDENT["username"])
        s.shot("10_login_identifier")
        s.press(By.CSS_SELECTOR, "#identifier-form button")
        s.click_points(STUDENT_POINTS[:2])
        s.shot("11_graphical_login_progress", full_page=False)
        s.click("btn-reset")
        # Wrong order -> generic failure
        s.click_points(list(reversed(STUDENT_POINTS)))
        s.click("btn-submit")
        s.wait.until(EC.visibility_of_element_located((By.ID, "gp-alert")))
        s.shot("12_login_failed", full_page=False)
        s.click_points(STUDENT_POINTS)
        s.click("btn-submit")
        s.wait.until(EC.url_contains("/dashboard/"))
        s.shot("13_user_dashboard")
        s.go("/profile/")
        s.shot("14_profile")
        s.go("/security-history/")
        s.shot("15_security_history")
        s.go("/evaluation/")
        s.shot("16_user_evaluation")
        s.go("/graphical-password/change/")
        s.shot("17_change_password_confirm")
        s.go("/quiz/")
        s.press(By.CSS_SELECTOR, ".quiz-option:nth-child(2)")
        s.shot("18_quiz_feedback")

        print("Lockout")
        s.logout()
        s.go("/login/")
        s.fill("id_identifier", "lockout.demo")
        s.press(By.CSS_SELECTOR, "#identifier-form button")
        for _ in range(5):
            s.click_points([(0.1, 0.1), (0.2, 0.2), (0.3, 0.3), (0.4, 0.4), (0.5, 0.5)])
            s.click("btn-submit")
            time.sleep(0.8)
        s.shot("19_account_locked", full_page=False)

        print("Recovery")
        s.go("/account/recovery/")
        s.shot("20_account_recovery")

        print("Administrator")
        s.go("/admin-dashboard/login/")
        s.fill("id_username", "admin")
        s.fill("id_password", "Admin@Demo2025")
        s.shot("21_admin_login")
        s.press(By.CSS_SELECTOR, "#admin-login-form button")
        s.wait.until(lambda drv: "Security Overview" in drv.page_source)
        time.sleep(1.2)
        s.shot("22_admin_dashboard")
        for path, name in [
            ("/admin-dashboard/users/", "23_admin_users"),
            ("/admin-dashboard/images/", "24_admin_images"),
            ("/admin-dashboard/images/add/", "25_admin_image_add"),
            ("/admin-dashboard/login-activity/", "26_admin_login_activity"),
            ("/admin-dashboard/failed-attempts/", "27_admin_failed_attempts"),
            ("/admin-dashboard/locked-accounts/", "28_admin_locked_accounts"),
            ("/admin-dashboard/analytics/", "29_admin_analytics"),
            ("/admin-dashboard/audit-logs/", "30_admin_audit_logs"),
            ("/admin-dashboard/settings/", "31_admin_settings"),
        ]:
            s.go(path)
            time.sleep(0.8)
            s.shot(name)

        print("Mobile layout")
        s.logout()
        s.use_mobile()
        s.go("/")
        s.shot("32_mobile_landing", full_page=False)
        s.go("/login/")
        s.fill("id_identifier", "asha.demo")
        s.press(By.CSS_SELECTOR, "#identifier-form button")
        s.click_points(CANAL_POINTS[:2])
        s.shot("33_mobile_graphical_login", full_page=False)
    finally:
        d.quit()
        AccountLockout.objects.update(failed_attempt_count=0, is_locked=False, locked_at=None, lockout_until=None)


if __name__ == "__main__":
    main()
