"""Module 05 (lockout, throttling), Module 08 (history) and authorization tests."""

import threading
from datetime import timedelta
from unittest import mock

from django.db import connection
from django.test import TransactionTestCase, override_settings
from django.utils import timezone

from authentication import services as auth_services
from core.testing import DEFAULT_POINTS, GraphiPassTestCase

from .models import AccountLockout, LoginAttempt, SecurityAuditLog

WRONG = [(0.95, 0.95)] * 5


class LockoutTests(GraphiPassTestCase):
    def setUp(self):
        super().setUp()
        self.image = self.make_image()
        self.user = self.make_user()
        self.enroll(self.user, self.image)
        self.start_login("alice")

    def fail(self, times):
        return [self.verify(self.image.pk, WRONG) for _ in range(times)]

    def test_failed_attempt_counting(self):
        """TC-LOCK-01 | Three wrong attempts | Consecutive failure counter = 3, account not locked"""
        self.fail(3)
        lockout = AccountLockout.objects.get(user=self.user)
        self.assertEqual(lockout.failed_attempt_count, 3)
        self.assertFalse(lockout.is_currently_locked)

    def test_lockout_after_five_failures(self):
        """TC-LOCK-02 | Five consecutive wrong attempts | 5th response HTTP 423 locked; lock lasts 5 minutes; audit +
        event logged"""
        responses = self.fail(5)
        self.assertEqual([r.status_code for r in responses], [401, 401, 401, 401, 423])
        lockout = AccountLockout.objects.get(user=self.user)
        self.assertTrue(lockout.is_currently_locked)
        self.assertAlmostEqual((lockout.lockout_until - lockout.locked_at).total_seconds(), 300, delta=1)
        self.assertTrue(LoginAttempt.objects.filter(event_type="ACCOUNT_LOCKED", user=self.user).exists())
        self.assertTrue(SecurityAuditLog.objects.filter(event_type="ACCOUNT_LOCKED", target_user=self.user).exists())

    def test_authentication_blocked_during_lockout(self):
        """TC-LOCK-03 | Correct points submitted while locked | Rejected (HTTP 423), no session"""
        self.fail(5)
        response = self.verify(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.status_code, 423)
        self.assertTrue(response.json()["locked"])
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(
            LoginAttempt.objects.filter(safe_failure_reason="ACCOUNT_LOCKED", event_type="GRAPHICAL_LOGIN").count(), 1
        )

    def test_authentication_permitted_after_expiry(self):
        """TC-LOCK-04 | Correct points after the 5-minute lock has expired | Login succeeds and lock is cleared"""
        self.fail(5)
        later = timezone.now() + timedelta(minutes=5, seconds=1)
        with mock.patch("django.utils.timezone.now", return_value=later):
            self.start_login("alice")
            response = self.verify(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.status_code, 200)
        lockout = AccountLockout.objects.get(user=self.user)
        self.assertFalse(lockout.is_locked)
        self.assertEqual(lockout.failed_attempt_count, 0)

    def test_success_resets_consecutive_failures(self):
        """TC-LOCK-05 | Four failures, one success, four more failures |
        Counter reset by success; account never locked"""
        self.fail(4)
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS).status_code, 200)
        self.client.logout()
        self.start_login("alice")
        self.fail(4)
        lockout = AccountLockout.objects.get(user=self.user)
        self.assertEqual(lockout.failed_attempt_count, 4)
        self.assertFalse(lockout.is_currently_locked)

    def test_administrator_unlock(self):
        """TC-LOCK-06 | Administrator unlocks a locked account | Lock removed, counter reset, audit entry written, user
        can log in"""
        self.fail(5)
        admin = self.make_admin()
        self.client.force_login(admin)
        response = self.client.post(f"/admin-dashboard/locked-accounts/{self.user.pk}/unlock/")
        self.assertRedirects(response, "/admin-dashboard/locked-accounts/")
        self.assertFalse(AccountLockout.objects.get(user=self.user).is_currently_locked)
        self.assertTrue(SecurityAuditLog.objects.filter(event_type="ACCOUNT_UNLOCKED", actor=admin).exists())
        self.client.logout()
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS).status_code, 200)

    def test_lockout_stored_in_database_not_session(self):
        """TC-LOCK-07 | Lock the account, then retry from a brand-new browser session | Still locked"""
        self.fail(5)
        from django.test import Client

        fresh = Client()
        fresh.post("/login/", {"identifier": "alice"})
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS, client=fresh).status_code, 423)

    @override_settings(GRAPHICAL_PASSWORD={**auth_services.settings.GRAPHICAL_PASSWORD, "THROTTLE_MAX_REQUESTS": 3})
    def test_request_throttling(self):
        """TC-LOCK-08 | More verification requests than the throttle allows from one IP |
        HTTP 429 'too many attempts'"""
        codes = [self.verify(self.image.pk, DEFAULT_POINTS[:1]).status_code for _ in range(4)]
        self.assertEqual(codes[-1], 429)


class ConcurrentLockoutTests(TransactionTestCase):
    """Concurrent requests must not bypass the lockout counter."""

    def test_concurrent_failures_cannot_bypass_lockout(self):
        """TC-LOCK-09 | 8 simultaneous wrong attempts from parallel threads | All recorded; exactly one lock; 3 blocked
        as locked"""
        import shutil
        import tempfile

        media = tempfile.mkdtemp()
        try:
            with override_settings(MEDIA_ROOT=media):
                helper = GraphiPassTestCase("setUp")
                image = helper.make_image()
                user = helper.make_user()
                helper.enroll(user, image)
            errors = []

            def attempt():
                try:
                    auth_services.attempt_graphical_login("alice", image.pk, WRONG)
                except Exception as exc:  # reported by the assertion below
                    errors.append(exc)
                finally:
                    connection.close()

            threads = [threading.Thread(target=attempt) for _ in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(errors, [])
            lockout = AccountLockout.objects.get(user=user)
            graphical = LoginAttempt.objects.filter(user=user, event_type="GRAPHICAL_LOGIN")
            self.assertEqual(graphical.count(), 8)
            self.assertEqual(lockout.total_lockouts, 1)
            self.assertTrue(lockout.is_currently_locked)
            # 5 attempts were counted before the lock; the remaining 3 were blocked as locked.
            self.assertEqual(graphical.filter(safe_failure_reason="ACCOUNT_LOCKED").count(), 3)
        finally:
            shutil.rmtree(media, ignore_errors=True)


class AuthorizationTests(GraphiPassTestCase):
    ADMIN_URLS = [
        "/admin-dashboard/",
        "/admin-dashboard/users/",
        "/admin-dashboard/images/",
        "/admin-dashboard/images/add/",
        "/admin-dashboard/login-activity/",
        "/admin-dashboard/failed-attempts/",
        "/admin-dashboard/locked-accounts/",
        "/admin-dashboard/analytics/",
        "/admin-dashboard/audit-logs/",
        "/admin-dashboard/settings/",
    ]

    def setUp(self):
        super().setUp()
        self.user = self.make_user()
        self.admin = self.make_admin()

    def test_normal_users_cannot_access_admin_routes(self):
        """TC-AUTHZ-01 | Ordinary user opens every admin URL | HTTP 403 Forbidden for all"""
        self.client.force_login(self.user)
        for url in self.ADMIN_URLS:
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_unauthenticated_users_cannot_access_dashboards(self):
        """TC-AUTHZ-02 | Anonymous visitor opens user and admin pages | Redirected to the relevant login page"""
        for url in ["/dashboard/", "/profile/", "/security-history/", "/evaluation/", "/graphical-password/change/"]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertTrue(response["Location"].startswith("/login/"), url)
        for url in self.ADMIN_URLS:
            self.assertTrue(self.client.get(url)["Location"].startswith("/admin-dashboard/login/"), url)

    def test_users_cannot_view_other_users_history(self):
        """TC-AUTHZ-03 | Bob views his history while Alice has attempts | Only Bob's records are shown"""
        bob = self.make_user("bob")
        LoginAttempt.objects.create(
            user=self.user, attempted_username="alice", success=False, safe_failure_reason="INVALID_SEQUENCE"
        )
        LoginAttempt.objects.create(user=bob, attempted_username="bob", success=True)
        self.client.force_login(bob)
        response = self.client.get("/security-history/")
        records = list(response.context["page_obj"])
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].user, bob)

    def test_only_admins_manage_images(self):
        """TC-AUTHZ-04 | Ordinary user posts an image upload and delete; admin uploads one | User gets 403; admin upload
        saved"""
        from core.testing import uploaded_image
        from gallery.models import AuthenticationImage

        image = self.make_image()
        self.client.force_login(self.user)
        self.assertEqual(self.client.post("/admin-dashboard/images/add/", {}).status_code, 403)
        self.assertEqual(self.client.post(f"/admin-dashboard/images/{image.pk}/delete/").status_code, 403)
        self.client.force_login(self.admin)
        response = self.client.post(
            "/admin-dashboard/images/add/",
            {
                "title": "Admin Upload",
                "category": "FLOWERS",
                "alt_text": "flowers",
                "description": "",
                "attribution": "",
                "is_active": "on",
                "image": uploaded_image("up.png", fmt="PNG"),
            },
        )
        self.assertRedirects(response, "/admin-dashboard/images/")
        self.assertTrue(AuthenticationImage.objects.filter(title="Admin Upload").exists())

    def test_admin_can_deactivate_user(self):
        """TC-AUTHZ-05 | Admin deactivates a user, and tries to deactivate himself | User inactive + audit log; self-
        change refused"""
        self.client.force_login(self.admin)
        self.client.post(f"/admin-dashboard/users/{self.user.pk}/toggle/")
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(SecurityAuditLog.objects.filter(event_type="USER_DEACTIVATED", target_user=self.user).exists())
        self.client.post(f"/admin-dashboard/users/{self.admin.pk}/toggle/")
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_admin_login_and_rejection_of_normal_user(self):
        """TC-AUTHZ-06 | Admin login with valid admin, wrong password, and a normal user's password | Only the admin is
        signed in"""
        r = self.client.post("/admin-dashboard/login/", {"username": "alice", "password": "Blue#Harbour58"})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        r = self.client.post("/admin-dashboard/login/", {"username": "boss", "password": "wrong"})
        self.assertNotIn("_auth_user_id", self.client.session)
        r = self.client.post("/admin-dashboard/login/", {"username": "boss", "password": "Admin#Strong99"})
        self.assertRedirects(r, "/admin-dashboard/")
        self.assertEqual(LoginAttempt.objects.filter(event_type="ADMIN_LOGIN").count(), 3)


class AnalyticsTests(GraphiPassTestCase):
    def test_dashboard_statistics_use_real_data(self):
        """TC-ANA-01 | Create 2 users, 3 successes, 1 failure, 1 lock | Admin overview and evaluation reflect exactly
        these numbers"""
        from security import analytics

        a = self.make_user("a1")
        self.make_user("b1", active=False)
        for _ in range(3):
            LoginAttempt.objects.create(user=a, attempted_username="a1", success=True, completion_time_ms=6000)
        LoginAttempt.objects.create(
            user=a,
            attempted_username="a1",
            success=False,
            safe_failure_reason="INVALID_SEQUENCE",
            completion_time_ms=10000,
        )
        LoginAttempt.objects.create(user=a, attempted_username="a1", success=False, event_type="ACCOUNT_LOCKED")
        stats = analytics.admin_overview()
        self.assertEqual((stats["total_users"], stats["active_users"], stats["inactive_users"]), (2, 1, 1))
        self.assertEqual((stats["total_attempts"], stats["successful_attempts"], stats["failed_attempts"]), (4, 3, 1))
        today = timezone.localdate()
        summary = analytics.evaluation_summary(today, today)
        self.assertEqual(summary["success_rate"], 75.0)
        self.assertEqual(summary["avg_completion_seconds"], 7.0)
        self.assertEqual(summary["lockout_events"], 1)
