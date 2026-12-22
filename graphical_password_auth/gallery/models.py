from django.db import models

from .validators import validate_authentication_image


class AuthenticationImage(models.Model):
    """A picture that users can choose for their graphical password."""

    class Category(models.TextChoices):
        NATURE = "NATURE", "Nature"
        ANIMALS = "ANIMALS", "Animals"
        LANDSCAPES = "LANDSCAPES", "Landscapes"
        BUILDINGS = "BUILDINGS", "Buildings"
        ABSTRACT = "ABSTRACT", "Abstract patterns"
        FLOWERS = "FLOWERS", "Flowers"

    title = models.CharField(max_length=120, unique=True)
    description = models.TextField(max_length=500, blank=True)
    alt_text = models.CharField(max_length=200, help_text="Short description read by screen readers.")
    image = models.ImageField(
        upload_to="authentication_images/",
        width_field="width",
        height_field="height",
        validators=[validate_authentication_image],
    )
    # Filled automatically by Django from the uploaded file. Used by the
    # verification algorithm to measure distances in true image proportions.
    width = models.PositiveIntegerField(editable=False, default=0)
    height = models.PositiveIntegerField(editable=False, default=0)
    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)
    attribution = models.CharField(max_length=255, blank=True, help_text="Photographer / licence credit.")
    is_active = models.BooleanField(default=True, help_text="Only active images are offered to users.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "title"]
        indexes = [models.Index(fields=["is_active", "category"])]

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"

    @property
    def aspect_ratio(self):
        return (self.width / self.height) if self.height else 1.5
