"""
Shared helpers for the automated tests.

Test docstrings follow the format  "TC-ID | description | expected result"
so that scripts/run_tests_report.py can build the testing report from the
real test run.
"""

import io
import json
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from authentication import services as auth_services
from gallery.models import AuthenticationImage

User = get_user_model()

DEFAULT_POINTS = [(0.10, 0.10), (0.30, 0.70), (0.50, 0.20), (0.70, 0.80), (0.90, 0.40)]
RECOVERY_PASSWORD = "Blue#Harbour58"


def image_bytes(width=800, height=600, fmt="JPEG", color=(30, 120, 200)):
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buffer, format=fmt)
    return buffer.getvalue()


def uploaded_image(name="test.jpg", width=800, height=600, fmt="JPEG"):
    content_type = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp", "GIF": "image/gif"}[fmt]
    return SimpleUploadedFile(name, image_bytes(width, height, fmt), content_type=content_type)


class GraphiPassTestCase(TestCase):
    """TestCase with a temporary media folder, cleared cache and factory helpers."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix="gp-test-media-")
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    def setUp(self):
        cache.clear()  # reset request throttling between tests

    # ---- factories -------------------------------------------------------
    def make_image(self, title="Test Image", category="NATURE", width=800, height=600, active=True):
        return AuthenticationImage.objects.create(
            title=title,
            category=category,
            alt_text=f"{title} alt",
            description="desc",
            image=uploaded_image(f"{title.replace(' ', '_')}.jpg", width, height),
            is_active=active,
        )

    def make_user(self, username="alice", email=None, active=True, **extra):
        user = User(
            username=username,
            email=email or f"{username}@example.com",
            full_name=username.title(),
            is_active=active,
            **extra,
        )
        user.set_password(RECOVERY_PASSWORD)
        user.save()
        return user

    def make_admin(self, username="boss"):
        return User.objects.create_superuser(
            username=username, email=f"{username}@example.com", password="Admin#Strong99", full_name="Admin User"
        )

    def enroll(self, user, image, points=None):
        points = points or DEFAULT_POINTS
        return auth_services.enroll_graphical_password(user, image.pk, points, points)

    # ---- HTTP helpers ----------------------------------------------------
    @staticmethod
    def as_payload(points):
        return [{"x": x, "y": y} for x, y in points]

    def start_login(self, identifier):
        return self.client.post("/login/", {"identifier": identifier})

    def verify(self, image_id, points, client=None):
        client = client or self.client
        body = {
            "image_id": image_id,
            "points": self.as_payload(points) if points is not None else None,
            "duration_ms": 4200,
        }
        return client.post("/graphical-verify/", json.dumps(body), content_type="application/json")
