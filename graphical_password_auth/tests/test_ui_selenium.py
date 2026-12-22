"""
Browser-level tests with Selenium (headless Chrome).

They start Django's live test server, open real pages and click on the real
HTML canvas. Selenium Manager downloads a matching chromedriver automatically.
If Chrome is not installed the tests are reported as skipped (not passed).
"""

import time

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings

from core.testing import DEFAULT_POINTS, GraphiPassTestCase

try:
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait
except ImportError:  # pragma: no cover
    webdriver = None


class SeleniumTestBase(StaticLiveServerTestCase):
    factory = GraphiPassTestCase("setUp")  # reuse the model factories

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if webdriver is None:
            cls.driver = None
            return
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1366,900")
        try:
            cls.driver = webdriver.Chrome(options=options)
        except WebDriverException:
            cls.driver = None

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "driver", None):
            cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        if self.driver is None:
            self.skipTest("Google Chrome / chromedriver is not available")
        import tempfile

        self._media = tempfile.mkdtemp()
        self._override = override_settings(MEDIA_ROOT=self._media)
        self._override.enable()
        from django.core.cache import cache

        cache.clear()
        self.driver.delete_all_cookies()
        self.wait = WebDriverWait(self.driver, 10)
        self.js_errors()  # clear log entries left by previous tests

    def tearDown(self):
        self._override.disable()
        import shutil

        shutil.rmtree(self._media, ignore_errors=True)

    # ---- helpers -----------------------------------------------------------
    def open(self, path):
        self.driver.get(self.live_server_url + path)

    def press(self, by, selector):
        el = self.wait.until(EC.presence_of_element_located((by, selector)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", el)

    def type(self, element_id, text):
        el = self.driver.find_element(By.ID, element_id)
        el.clear()
        el.send_keys(text)

    def click_points(self, points):
        canvas = self.wait.until(EC.presence_of_element_located((By.ID, "gp-canvas")))
        self.wait.until(lambda d: d.execute_script("return document.querySelector('.gp-loading') === null"))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", canvas)
        time.sleep(0.2)
        w, h = canvas.size["width"], canvas.size["height"]
        for x, y in points:
            ActionChains(self.driver).move_to_element_with_offset(
                canvas, int(x * w - w / 2), int(y * h - h / 2)
            ).click().perform()

    def js_errors(self):
        try:
            # Only JavaScript errors count; expected HTTP 401/423 responses are network entries.
            return [
                e for e in self.driver.get_log("browser") if e["level"] == "SEVERE" and e.get("source") != "network"
            ]
        except Exception:
            return []


class UserJourneyUITests(SeleniumTestBase):
    def test_registration_enrollment_dashboard(self):
        """TC-UI-01 | In Chrome: register, pick an image, click 5 points, confirm them | Redirected to the user
        dashboard showing the enrolled image"""
        self.factory.make_image("Castle", "BUILDINGS")
        self.open("/register/")
        self.type("id_full_name", "Selenium Tester")
        self.type("id_username", "seltester")
        self.type("id_email", "sel@example.com")
        self.type("id_recovery_password", "Orange#Kite93")
        self.type("id_recovery_password_confirm", "Orange#Kite93")
        self.press(By.ID, "id_accept_terms")
        self.press(By.CSS_SELECTOR, "#register-form button[type=submit]")
        self.wait.until(EC.url_contains("/graphical-enrollment/"))
        self.press(By.CSS_SELECTOR, "a.select-image")
        self.click_points(DEFAULT_POINTS)
        self.assertIn("5 / 5", self.driver.find_element(By.ID, "gp-counter").text)
        self.press(By.ID, "btn-next")
        self.click_points(DEFAULT_POINTS)
        self.press(By.ID, "btn-save")
        self.wait.until(EC.url_contains("/dashboard/"))
        self.assertIn("Welcome, Selenium Tester", self.driver.page_source)
        self.assertIn("Castle", self.driver.page_source)
        self.assertEqual(self.js_errors(), [])

    def test_graphical_login_success_and_failure(self):
        """TC-UI-02 | In Chrome: wrong-order clicks, then correct clicks | Generic error shown first; then signed in to
        the dashboard"""
        image = self.factory.make_image("Castle", "BUILDINGS")
        user = self.factory.make_user("uiuser")
        self.factory.enroll(user, image)
        self.open("/login/")
        self.type("id_identifier", "uiuser")
        self.press(By.CSS_SELECTOR, "#identifier-form button")
        self.click_points(list(reversed(DEFAULT_POINTS)))
        self.press(By.ID, "btn-submit")
        alert = self.wait.until(EC.visibility_of_element_located((By.ID, "gp-alert")))
        self.assertIn("Authentication failed", alert.text)
        # Enrolled points must never appear in the page.
        self.assertNotIn(
            "0.3", self.driver.execute_script("return document.getElementById('login-config').textContent")
        )
        self.click_points(DEFAULT_POINTS)
        self.press(By.ID, "btn-submit")
        self.wait.until(EC.url_contains("/dashboard/"))
        self.assertIn("Successful sign-ins", self.driver.page_source)

    def test_lockout_message_in_browser(self):
        """TC-UI-03 | In Chrome: five wrong attempts | Locked warning displayed and Sign-in disabled"""
        image = self.factory.make_image("Castle", "BUILDINGS")
        user = self.factory.make_user("lockme")
        self.factory.enroll(user, image)
        self.open("/login/")
        self.type("id_identifier", "lockme")
        self.press(By.CSS_SELECTOR, "#identifier-form button")
        for _ in range(5):
            self.click_points([(0.95, 0.95)] * 5)
            self.press(By.ID, "btn-submit")
            self.wait.until(lambda d: "Verifying" not in d.find_element(By.ID, "btn-submit").text)
            time.sleep(0.3)
        alert = self.driver.find_element(By.ID, "gp-alert")
        self.assertIn("temporarily locked", alert.text)
        self.assertFalse(self.driver.find_element(By.ID, "btn-submit").is_enabled())


class AdminUITests(SeleniumTestBase):
    def test_admin_dashboard_charts(self):
        """TC-UI-04 | In Chrome: administrator signs in | Admin dashboard shows statistics and renders 4 Chart.js charts
        without JS errors"""
        self.factory.make_admin("chief")
        self.factory.make_image("Castle", "BUILDINGS")
        self.open("/admin-dashboard/login/")
        self.type("id_username", "chief")
        self.type("id_password", "Admin#Strong99")
        self.press(By.CSS_SELECTOR, "#admin-login-form button")
        self.wait.until(lambda d: "Security Overview" in d.page_source)
        rendered = self.driver.execute_script(
            "return ['adminOutcome','adminDaily','adminRegistrations','adminCategories']"
            ".filter(id => window.Chart && Chart.getChart(document.getElementById(id))).length"
        )
        self.assertEqual(rendered, 4)
        self.assertEqual(self.js_errors(), [])

    def test_normal_user_blocked_from_admin_ui(self):
        """TC-UI-05 | In Chrome: signed-in ordinary user opens /admin-dashboard/ | 403 Access denied page"""
        image = self.factory.make_image("Castle", "BUILDINGS")
        user = self.factory.make_user("plain")
        self.factory.enroll(user, image)
        self.open("/login/")
        self.type("id_identifier", "plain")
        self.press(By.CSS_SELECTOR, "#identifier-form button")
        self.click_points(DEFAULT_POINTS)
        self.press(By.ID, "btn-submit")
        self.wait.until(EC.url_contains("/dashboard/"))
        self.open("/admin-dashboard/")
        self.assertIn("Access denied", self.driver.page_source)
