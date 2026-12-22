"""
Encryption of graphical credentials with Fernet.

Why encryption and not hashing?
    A text password can be hashed because the user must type it exactly.
    Click points are never exactly the same twice, so the server needs the
    original numbers to check whether a new click is "close enough" (within
    the tolerance). Reversible, authenticated encryption (Fernet = AES-128-CBC
    + HMAC-SHA256) protects the numbers while they are stored.

The key comes from the GRAPHICAL_PASSWORD_ENCRYPTION_KEY environment variable
and is separate from Django's SECRET_KEY. If the key is lost, stored
credentials cannot be decrypted and users must re-enroll (via account recovery).
"""

import json

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class CredentialDecryptionError(Exception):
    """Raised when a stored credential cannot be decrypted or is corrupted."""


def _get_fernet():
    key = settings.GRAPHICAL_PASSWORD_ENCRYPTION_KEY
    if not key:
        raise ImproperlyConfigured(
            "GRAPHICAL_PASSWORD_ENCRYPTION_KEY is not set. Run "
            "'python manage.py generate_encryption_key' and add the key to your .env file."
        )
    try:
        return Fernet(key.encode() if isinstance(key, str) else key)
    except (ValueError, TypeError) as exc:
        raise ImproperlyConfigured("GRAPHICAL_PASSWORD_ENCRYPTION_KEY is not a valid Fernet key.") from exc


def encrypt_points(image_id, points):
    """
    Encrypt an ordered list of normalised points.

    `points` is a list of (x, y) pairs between 0 and 1. The image id is stored
    inside the encrypted payload too, so the credential is bound to its image.
    Returns the Fernet token as bytes.
    """
    payload = {
        "v": 1,
        "image_id": int(image_id),
        "points": [[round(float(x), 6), round(float(y), 6)] for x, y in points],
    }
    return _get_fernet().encrypt(json.dumps(payload).encode("utf-8"))


def decrypt_points(token):
    """
    Decrypt a stored token and return (image_id, points).

    Raises CredentialDecryptionError for a wrong key, tampered data or an
    unexpected format. The error message never contains coordinate values.
    """
    if isinstance(token, memoryview):
        token = token.tobytes()
    try:
        raw = _get_fernet().decrypt(bytes(token))
        payload = json.loads(raw.decode("utf-8"))
        image_id = int(payload["image_id"])
        points = [(float(x), float(y)) for x, y in payload["points"]]
    except (InvalidToken, ValueError, KeyError, TypeError) as exc:
        raise CredentialDecryptionError("Stored graphical credential could not be decrypted.") from exc
    return image_id, points
