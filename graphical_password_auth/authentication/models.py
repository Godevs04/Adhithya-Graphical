from django.conf import settings
from django.db import models


class GraphicalCredential(models.Model):
    """
    A user's graphical password.

    The ordered click points are NEVER stored as readable numbers. They are
    serialised to JSON and encrypted with Fernet (see `encryption.py`); only the
    encrypted token is saved in `encrypted_coordinate_data`.
    """

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="graphical_credential")
    authentication_image = models.ForeignKey(
        "gallery.AuthenticationImage", on_delete=models.PROTECT, related_name="credentials"
    )
    encrypted_coordinate_data = models.BinaryField(editable=False)
    # Increases by one every time the user re-enrolls. Also used to invalidate
    # old account-recovery links.
    credential_version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "graphical credential"

    def __str__(self):
        return f"Graphical credential of {self.user} (v{self.credential_version})"
