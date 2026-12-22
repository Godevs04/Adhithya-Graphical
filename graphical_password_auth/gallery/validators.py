"""Validation rules for uploaded authentication images."""

from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


def validate_authentication_image(uploaded_file):
    """
    Accept only real JPEG/PNG/WEBP images within the size limits.

    The file extension alone is not trusted: Pillow opens the file and checks
    the actual image format and dimensions.
    """
    max_bytes = settings.AUTH_IMAGE_MAX_UPLOAD_MB * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(f"Image file is too large. The maximum size is {settings.AUTH_IMAGE_MAX_UPLOAD_MB} MB.")

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img_format = img.format
            width, height = img.size
            img.verify()  # detects truncated / corrupted files
    except (UnidentifiedImageError, OSError, SyntaxError) as error:
        raise ValidationError("The uploaded file is not a valid image.") from error
    finally:
        uploaded_file.seek(0)

    if img_format not in settings.AUTH_IMAGE_ALLOWED_FORMATS:
        allowed = ", ".join(settings.AUTH_IMAGE_ALLOWED_FORMATS)
        raise ValidationError(f"Unsupported image format. Allowed formats: {allowed}.")

    if width < settings.AUTH_IMAGE_MIN_WIDTH or height < settings.AUTH_IMAGE_MIN_HEIGHT:
        raise ValidationError(
            f"Image is too small ({width}×{height}). Minimum size is "
            f"{settings.AUTH_IMAGE_MIN_WIDTH}×{settings.AUTH_IMAGE_MIN_HEIGHT} pixels."
        )
