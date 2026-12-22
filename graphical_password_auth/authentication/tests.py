"""Modules 03, 04 and 07 – enrollment, encryption, verification and tolerance tests."""

import json
import time

from django.test import override_settings

from core.testing import DEFAULT_POINTS, RECOVERY_PASSWORD, GraphiPassTestCase
from security.models import LoginAttempt

from . import services
from .encryption import CredentialDecryptionError, decrypt_points, encrypt_points
from .models import GraphicalCredential
from .validators import PointValidationError, parse_points


class EncryptionTests(GraphiPassTestCase):
    def test_credential_encryption(self):
        """TC-ENR-04 | Encrypt a point sequence | Stored bytes contain no readable coordinates"""
        token = encrypt_points(7, DEFAULT_POINTS)
        self.assertNotIn(b"0.3", token)
        self.assertNotIn(b"points", token)
        self.assertTrue(token.startswith(b"gAAAA"))  # Fernet token prefix

    def test_credential_decryption(self):
        """TC-ENR-05 | Decrypt an encrypted sequence | Original image id and points returned in order"""
        image_id, points = decrypt_points(encrypt_points(7, DEFAULT_POINTS))
        self.assertEqual(image_id, 7)
        self.assertEqual(points, DEFAULT_POINTS)

    def test_decryption_with_wrong_key_fails_safely(self):
        """TC-ENR-07 | Decrypt with a different key or tampered data | CredentialDecryptionError raised (no crash, no
        data leak)"""
        token = encrypt_points(1, DEFAULT_POINTS)
        from cryptography.fernet import Fernet

        with (
            override_settings(GRAPHICAL_PASSWORD_ENCRYPTION_KEY=Fernet.generate_key().decode()),
            self.assertRaises(CredentialDecryptionError),
        ):
            decrypt_points(token)
        with self.assertRaises(CredentialDecryptionError):
            decrypt_points(token[:-5] + b"abcde")


class EnrollmentTests(GraphiPassTestCase):
    def setUp(self):
        super().setUp()
        self.image = self.make_image()
        self.user = self.make_user()

    def _start_flow(self, purpose="registration"):
        session = self.client.session
        session["gp_enrollment"] = {"user_id": self.user.pk, "purpose": purpose, "expires": time.time() + 600}
        session.save()

    def _save(self, image_id, points, confirmation=None):
        body = {
            "image_id": image_id,
            "points": self.as_payload(points),
            "confirmation_points": self.as_payload(confirmation if confirmation is not None else points),
        }
        return self.client.post("/graphical-enrollment/save/", json.dumps(body), content_type="application/json")

    def test_successful_enrollment(self):
        """TC-ENR-01 | Enroll 5 valid points with matching confirmation | Credential saved encrypted, user signed in"""
        self._start_flow()
        response = self._save(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["redirect"], "/dashboard/")
        credential = GraphicalCredential.objects.get(user=self.user)
        self.assertEqual(credential.credential_version, 1)
        self.assertEqual(decrypt_points(credential.encrypted_coordinate_data)[1], DEFAULT_POINTS)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_incorrect_point_count(self):
        """TC-ENR-02 | Enroll with 4 points and with 6 points | Rejected (HTTP 400), nothing stored"""
        self._start_flow()
        self.assertEqual(self._save(self.image.pk, DEFAULT_POINTS[:4]).status_code, 400)
        self.assertEqual(self._save(self.image.pk, DEFAULT_POINTS + [(0.5, 0.5)]).status_code, 400)
        self.assertFalse(GraphicalCredential.objects.exists())

    def test_invalid_image_reference(self):
        """TC-ENR-03 | Enroll with a non-existent and an inactive image id | Rejected with 'image not available'"""
        self._start_flow()
        inactive = self.make_image("Off", active=False)
        for image_id in (9999, inactive.pk, "abc"):
            response = self._save(image_id, DEFAULT_POINTS)
            self.assertEqual(response.status_code, 400)
            self.assertIn("not available", response.json()["message"])

    def test_confirmation_mismatch_and_close_points(self):
        """TC-ENR-08 | Confirmation differs, or two points almost overlap | Both enrollments rejected"""
        self._start_flow()
        wrong_confirm = list(reversed(DEFAULT_POINTS))
        self.assertEqual(self._save(self.image.pk, DEFAULT_POINTS, wrong_confirm).status_code, 400)
        close = [(0.5, 0.5), (0.51, 0.51), (0.1, 0.1), (0.9, 0.9), (0.1, 0.9)]
        response = self._save(self.image.pk, close)
        self.assertIn("too close", response.json()["message"])

    def test_reenrollment(self):
        """TC-ENR-06 | Re-enroll an existing user via the change-password flow | Old credential replaced, version
        incremented"""
        self.enroll(self.user, self.image)
        new_image = self.make_image("New", "FLOWERS")
        self.client.force_login(self.user)
        response = self.client.post("/graphical-password/change/", {"recovery_password": RECOVERY_PASSWORD})
        self.assertRedirects(response, "/graphical-enrollment/")
        new_points = [(0.15, 0.85), (0.35, 0.15), (0.55, 0.55), (0.75, 0.25), (0.95, 0.95)]
        self.assertEqual(self._save(new_image.pk, new_points).status_code, 200)
        credential = GraphicalCredential.objects.get(user=self.user)
        self.assertEqual(credential.credential_version, 2)
        self.assertEqual(credential.authentication_image, new_image)
        self.assertEqual(GraphicalCredential.objects.count(), 1)

    def test_change_requires_recovery_password(self):
        """TC-ENR-09 | Change graphical password with a wrong recovery password | Refused; no enrollment session; audit
        logged"""
        self.enroll(self.user, self.image)
        self.client.force_login(self.user)
        response = self.client.post("/graphical-password/change/", {"recovery_password": "wrong-password"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("gp_enrollment", self.client.session)
        self.assertTrue(self.user.audit_events.filter(event_type="CONFIRM_FAILED").exists())

    def test_enrollment_without_session_is_refused(self):
        """TC-ENR-10 | POST to enrollment save without an enrollment flow | HTTP 403"""
        self.assertEqual(self._save(self.image.pk, DEFAULT_POINTS).status_code, 403)


class ToleranceAlgorithmTests(GraphiPassTestCase):
    def test_distance_uses_real_proportions(self):
        """TC-TOL-01 | Distance of a 0.1 horizontal step on an 800×600 image | Equals 80px / 1000px = 0.08"""
        self.assertAlmostEqual(services.normalized_distance((0, 0), (0.1, 0), 800, 600), 0.08)

    def test_parse_points_rejects_bad_values(self):
        """TC-TOL-02 | Parse out-of-range, non-numeric, NaN and missing points | PointValidationError for each"""
        bad_inputs = [
            None,
            "x",
            [{"x": 1.5, "y": 0.2}] * 5,
            [{"x": "a", "y": 0}] * 5,
            [{"x": float("nan"), "y": 0}] * 5,
            [{"y": 0}] * 5,
        ]
        for bad in bad_inputs:
            with self.assertRaises(PointValidationError):
                parse_points(bad)
        self.assertEqual(len(parse_points([[0.1, 0.2]] * 5)), 5)


class GraphicalLoginTests(GraphiPassTestCase):
    def setUp(self):
        super().setUp()
        self.image = self.make_image()  # 800 x 600, diagonal 1000 px -> 5% tolerance = 50 px
        self.user = self.make_user()
        self.enroll(self.user, self.image)

    def test_successful_login(self):
        """TC-AUTH-01 | Correct image and exact points | HTTP 200, session created, success logged"""
        self.start_login("alice")
        response = self.verify(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)
        self.assertTrue(LoginAttempt.objects.filter(user=self.user, success=True).exists())

    def test_login_with_email_identifier(self):
        """TC-AUTH-02 | Sign in using the e-mail address (upper case) instead of username | Login succeeds"""
        self.start_login("ALICE@example.com")
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS).status_code, 200)

    def test_incorrect_click_sequence(self):
        """TC-AUTH-03 | Completely different points | HTTP 401, generic message, failure logged without coordinates"""
        self.start_login("alice")
        response = self.verify(self.image.pk, [(0.9, 0.9)] * 5)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["message"], services.GENERIC_FAILURE)
        attempt = LoginAttempt.objects.get(user=self.user, success=False)
        self.assertEqual(attempt.safe_failure_reason, "INVALID_SEQUENCE")
        self.assertNotIn("0.9", str(attempt.__dict__))

    def test_incorrect_image(self):
        """TC-AUTH-04 | Correct points submitted for a different image id | HTTP 401, IMAGE_MISMATCH recorded"""
        other = self.make_image("Other")
        self.start_login("alice")
        self.assertEqual(self.verify(other.pk, DEFAULT_POINTS).status_code, 401)
        self.assertEqual(LoginAttempt.objects.get(success=False).safe_failure_reason, "IMAGE_MISMATCH")

    def test_wrong_point_order(self):
        """TC-AUTH-05 | Correct points in reverse order | HTTP 401 (order matters)"""
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, list(reversed(DEFAULT_POINTS))).status_code, 401)

    def test_clicks_within_tolerance(self):
        """TC-AUTH-06 | Every point shifted 40 px (4% of diagonal, inside 5%) | Login succeeds"""
        shifted = [(x + 40 / 800, y) if x < 0.9 else (x - 40 / 800, y) for x, y in DEFAULT_POINTS]
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, shifted).status_code, 200)

    def test_clicks_outside_tolerance(self):
        """TC-AUTH-07 | One point shifted 60 px (6% of diagonal, outside 5%) | Login fails"""
        points = list(DEFAULT_POINTS)
        points[2] = (points[2][0] + 60 / 800, points[2][1])
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, points).status_code, 401)

    def test_incomplete_click_sequence(self):
        """TC-AUTH-08 | Only 3 of 5 points submitted | Rejected (INVALID_REQUEST), counts as a failed attempt"""
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS[:3]).status_code, 401)
        self.assertEqual(LoginAttempt.objects.get(success=False).safe_failure_reason, "INVALID_REQUEST")
        self.assertEqual(self.user.lockout.failed_attempt_count, 1)

    def test_missing_credentials(self):
        """TC-AUTH-09 | Verification request with no points / no image | Rejected, no session created"""
        self.start_login("alice")
        response = self.client.post("/graphical-verify/", "{}", content_type="application/json")
        self.assertEqual(response.status_code, 401)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_invalid_session(self):
        """TC-AUTH-10 | Verify without first entering a username (no login challenge) | HTTP 400 'session expired'"""
        response = self.verify(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.status_code, 400)
        self.assertIn("expired", response.json()["message"])

    def test_unknown_user_gets_decoy_image_and_generic_error(self):
        """TC-AUTH-11 | Sign in as a non-existent user | Same image page shown (decoy), generic failure message"""
        response = self.start_login("ghost")
        self.assertRedirects(response, "/graphical-login/")
        page = self.client.get("/graphical-login/")
        self.assertEqual(page.status_code, 200)
        response = self.verify(self.image.pk, DEFAULT_POINTS)
        self.assertEqual(response.json()["message"], services.GENERIC_FAILURE)

    def test_login_page_does_not_expose_credential(self):
        """TC-AUTH-12 | Inspect the graphical login page source | No stored coordinates or encrypted data present"""
        self.start_login("alice")
        html = self.client.get("/graphical-login/").content.decode()
        for _x, y in DEFAULT_POINTS:
            self.assertNotIn(str(y), html.replace("0.0", ""))
        token = GraphicalCredential.objects.get(user=self.user).encrypted_coordinate_data
        self.assertNotIn(bytes(token).decode()[:30], html)

    def test_inactive_user_cannot_login(self):
        """TC-AUTH-13 | Deactivated user submits correct points | Login refused"""
        self.user.is_active = False
        self.user.save()
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS).status_code, 401)

    def test_logout_requires_post_and_flushes_session(self):
        """TC-AUTH-14 | Logout via GET and then via POST | GET refused (405); POST ends the session"""
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.client.post("/logout/")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)

    def test_csrf_protection_on_verify(self):
        """TC-AUTH-15 | Verification request without a CSRF token | Rejected with HTTP 403"""
        from django.test import Client

        client = Client(enforce_csrf_checks=True)
        client.post("/login/", {"identifier": "alice"})  # CSRF also blocks this step
        response = self.verify(self.image.pk, DEFAULT_POINTS, client=client)
        self.assertEqual(response.status_code, 403)
