from django.contrib.auth.models import AbstractUser, UserManager
from django.core.validators import RegexValidator
from django.db import models

mobile_number_validator = RegexValidator(
    regex=r"^\+?[0-9]{10,15}$",
    message="Enter a valid mobile number with 10 to 15 digits (an optional leading + is allowed).",
)


class User(AbstractUser):
    """
    Application user.

    Extends Django's built-in user so that we keep Django's password hashing,
    permissions and admin support, and add the fields our project needs.

    * Ordinary users log in with their graphical password. Their conventional
      `password` field holds a hashed *recovery password* that is only used to
      confirm sensitive actions (changing the graphical password).
    * Administrators are Django staff users and log in with username + password.
    """

    class Role(models.TextChoices):
        USER = "USER", "User"
        ADMIN = "ADMIN", "Administrator"

    full_name = models.CharField(max_length=150)
    email = models.EmailField("email address", unique=True)
    mobile_number = models.CharField(max_length=16, blank=True, validators=[mobile_number_validator])
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    email_verified = models.BooleanField(default=False)

    objects = UserManager()

    REQUIRED_FIELDS = ["email", "full_name"]

    class Meta:
        ordering = ["-date_joined"]
        indexes = [models.Index(fields=["role", "is_active"])]

    def __str__(self):
        return self.username

    @property
    def is_administrator(self):
        """True for users allowed into the administrator dashboard."""
        return self.is_active and (self.is_staff or self.is_superuser)

    @property
    def display_name(self):
        return self.full_name or self.username

    @property
    def initials(self):
        parts = self.display_name.split()
        return "".join(p[0] for p in parts[:2]).upper() or "U"

    def save(self, *args, **kwargs):
        # Keep the role field consistent with Django's staff flag.
        self.role = self.Role.ADMIN if (self.is_staff or self.is_superuser) else self.Role.USER
        if self.email:
            # Store e-mail in lower case so uniqueness is case-insensitive.
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
