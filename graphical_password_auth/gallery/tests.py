"""Module 02 – image gallery and upload validation tests."""

from django.core.exceptions import ValidationError

from core.testing import GraphiPassTestCase, uploaded_image

from .models import AuthenticationImage
from .validators import validate_authentication_image


class ImageValidationTests(GraphiPassTestCase):
    def test_valid_image_accepted(self):
        """TC-IMG-01 | Validate an 800×600 JPEG | Accepted; width/height stored automatically"""
        image = self.make_image()
        self.assertEqual((image.width, image.height), (800, 600))

    def test_too_small_image_rejected(self):
        """TC-IMG-02 | Validate a 200×150 image | Rejected as too small"""
        with self.assertRaises(ValidationError):
            validate_authentication_image(uploaded_image(width=200, height=150))

    def test_wrong_format_rejected(self):
        """TC-IMG-03 | Validate a GIF and a fake .jpg text file | Both rejected"""
        with self.assertRaises(ValidationError):
            validate_authentication_image(uploaded_image("a.gif", fmt="GIF"))
        from django.core.files.uploadedfile import SimpleUploadedFile

        with self.assertRaises(ValidationError):
            validate_authentication_image(SimpleUploadedFile("fake.jpg", b"not an image", content_type="image/jpeg"))

    def test_file_size_limit(self):
        """TC-IMG-04 | Validate a file larger than the 5 MB limit | Rejected with a size error"""
        big = uploaded_image()
        big.size = 6 * 1024 * 1024
        with self.assertRaisesMessage(ValidationError, "too large"):
            validate_authentication_image(big)

    def test_only_active_images_in_gallery(self):
        """TC-IMG-05 | Open the enrollment gallery with one active and one inactive image | Only the active image is
        listed"""
        self.make_image("Visible")
        self.make_image("Hidden", active=False)
        user = self.make_user()
        session = self.client.session
        import time

        session["gp_enrollment"] = {"user_id": user.pk, "purpose": "registration", "expires": time.time() + 600}
        session.save()
        response = self.client.get("/graphical-enrollment/")
        titles = [img.title for img in response.context["images"]]
        self.assertEqual(titles, ["Visible"])
        self.assertContains(response, 'alt="Visible alt"')
        self.assertEqual(AuthenticationImage.objects.count(), 2)
