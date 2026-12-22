"""Module 01 (registration), profile, e-mail verification and Module 12 (recovery) tests."""

import re

from django.core import mail

from authentication.models import GraphicalCredential
from core.testing import DEFAULT_POINTS, RECOVERY_PASSWORD, GraphiPassTestCase

from .models import User

VALID = {
    "full_name": "Kavya Sharma",
    "email": "kavya@example.com",
    "username": "kavya01",
    "mobile_number": "+919876543210",
    "recovery_password": "Maple#River62",
    "recovery_password_confirm": "Maple#River62",
    "accept_terms": "on",
}


class RegistrationTests(GraphiPassTestCase):
    def test_successful_registration(self):
        """TC-REG-01 | Register with valid details | Account created, password hashed, redirected to enrollment"""
        response = self.client.post("/register/", VALID)
        self.assertRedirects(response, "/graphical-enrollment/")
        user = User.objects.get(username="kavya01")
        self.assertEqual(user.full_name, "Kavya Sharma")
        self.assertTrue(user.password.startswith("pbkdf2_"))
        self.assertTrue(user.check_password("Maple#River62"))
        self.assertEqual(user.role, User.Role.USER)
        self.assertEqual(len(mail.outbox), 1)  # verification e-mail

    def test_duplicate_email(self):
        """TC-REG-02 | Register with an e-mail already in use (different case) | Rejected with an e-mail error"""
        self.make_user("existing", email="kavya@example.com")
        response = self.client.post("/register/", {**VALID, "email": "KAVYA@example.com"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="kavya01").exists())

    def test_duplicate_username(self):
        """TC-REG-03 | Register with an existing username (different case) | Rejected with a username error"""
        self.make_user("Kavya01", email="other@example.com")
        response = self.client.post("/register/", VALID)
        self.assertIn("username", response.context["form"].errors)

    def test_invalid_input(self):
        """TC-REG-04 | Invalid e-mail, mobile and weak/mismatched password | Each field reports a validation error"""
        data = {
            **VALID,
            "email": "not-an-email",
            "mobile_number": "12ab",
            "recovery_password": "12345678",
            "recovery_password_confirm": "different",
        }
        response = self.client.post("/register/", data)
        errors = response.context["form"].errors
        for field in ("email", "mobile_number", "recovery_password", "recovery_password_confirm"):
            self.assertIn(field, errors)
        self.assertEqual(User.objects.count(), 0)

    def test_missing_required_fields(self):
        """TC-REG-05 | Submit an empty registration form | Required-field errors, no account created"""
        response = self.client.post("/register/", {})
        errors = response.context["form"].errors
        for field in ("full_name", "email", "username", "recovery_password", "accept_terms"):
            self.assertIn(field, errors)
        self.assertNotIn("mobile_number", errors)  # optional
        self.assertEqual(User.objects.count(), 0)


class ProfileAndEmailTests(GraphiPassTestCase):
    def test_profile_update(self):
        """TC-PRO-01 | User updates name and e-mail on the profile page |
        Saved; e-mail marked unverified; audit logged"""
        user = self.make_user(email_verified=True)
        self.client.force_login(user)
        response = self.client.post(
            "/profile/", {"full_name": "Alice Cooper", "email": "new@example.com", "mobile_number": ""}
        )
        self.assertRedirects(response, "/profile/")
        user.refresh_from_db()
        self.assertEqual(user.email, "new@example.com")
        self.assertFalse(user.email_verified)
        self.assertTrue(user.audit_events.filter(event_type="PROFILE_UPDATED").exists())

    def test_email_verification_link(self):
        """TC-PRO-02 | Open the e-mailed verification link | E-mail marked verified; link cannot be reused"""
        self.client.post("/register/", VALID)
        link = re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)
        self.client.get(link)
        user = User.objects.get(username="kavya01")
        self.assertTrue(user.email_verified)
        self.client.get(link)  # second use: token no longer valid because email_verified changed
        self.assertEqual(user.audit_events.filter(event_type="EMAIL_VERIFIED").count(), 1)


class RecoveryTests(GraphiPassTestCase):
    def setUp(self):
        super().setUp()
        self.image = self.make_image()
        self.other_image = self.make_image("Second", "ANIMALS")
        self.user = self.make_user()
        self.enroll(self.user, self.image)

    def _recovery_link(self):
        self.client.post("/account/recovery/", {"email": "alice@example.com"})
        return re.search(r"http://testserver(\S+)", mail.outbox[-1].body).group(1)

    def test_recovery_does_not_reveal_accounts(self):
        """TC-REC-01 | Request recovery for unknown and known e-mails | Same redirect page; e-mail sent only for real
        account"""
        r1 = self.client.post("/account/recovery/", {"email": "nobody@example.com"})
        r2 = self.client.post("/account/recovery/", {"email": "alice@example.com"})
        self.assertRedirects(r1, "/account/recovery/sent/")
        self.assertRedirects(r2, "/account/recovery/sent/")
        self.assertEqual(len(mail.outbox), 1)
        self.assertNotIn("0.1", mail.outbox[0].body)  # no coordinates in the e-mail

    def test_recovery_reenrollment_invalidates_old_credential(self):
        """TC-REC-02 | Follow recovery link and enroll new points | New credential stored (v2), old points rejected,
        link single-use"""
        link = self._recovery_link()
        self.assertRedirects(self.client.get(link), "/graphical-enrollment/")
        new_points = [(0.2, 0.2), (0.4, 0.4), (0.6, 0.6), (0.8, 0.8), (0.2, 0.8)]
        import json

        response = self.client.post(
            "/graphical-enrollment/save/",
            json.dumps(
                {
                    "image_id": self.other_image.pk,
                    "points": self.as_payload(new_points),
                    "confirmation_points": self.as_payload(new_points),
                }
            ),
            content_type="application/json",
        )
        self.assertTrue(response.json()["success"])
        credential = GraphicalCredential.objects.get(user=self.user)
        self.assertEqual(credential.credential_version, 2)
        self.assertEqual(credential.authentication_image, self.other_image)
        # old points on old image now fail
        self.start_login("alice")
        self.assertEqual(self.verify(self.image.pk, DEFAULT_POINTS).status_code, 401)
        # the same link cannot be used again
        self.assertEqual(self.client.get(link).status_code, 400)

    def test_invalid_recovery_token(self):
        """TC-REC-03 | Open a recovery link with a tampered token |
        Invalid-link page (HTTP 400), no enrollment session"""
        link = self._recovery_link()
        response = self.client.get(link[:-3] + "xyz/")
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("gp_enrollment", self.client.session)

    def test_recovery_password_is_hashed(self):
        """TC-REC-04 | Inspect stored recovery password | Stored as Django PBKDF2 hash, never plaintext"""
        self.assertNotIn(RECOVERY_PASSWORD, self.user.password)
        self.assertTrue(self.user.password.startswith("pbkdf2_sha256$"))
