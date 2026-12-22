from django import forms

from .models import AuthenticationImage


class AuthenticationImageForm(forms.ModelForm):
    """Administrator form for adding or editing authentication images."""

    class Meta:
        model = AuthenticationImage
        fields = ["title", "category", "image", "description", "alt_text", "attribution", "is_active"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/jpeg,image/png,image/webp"}
            ),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "alt_text": forms.TextInput(attrs={"class": "form-control"}),
            "attribution": forms.TextInput(attrs={"class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        help_texts = {"image": "JPEG, PNG or WEBP, at most 5 MB, at least 400×300 pixels."}

    def clean_title(self):
        title = " ".join(self.cleaned_data["title"].split())
        if len(title) < 3:
            raise forms.ValidationError("Title must be at least 3 characters.")
        return title
