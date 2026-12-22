from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import UsernameField

from .models import User, mobile_number_validator


class StyledFormMixin:
    """Adds Bootstrap classes to every widget so templates stay short."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            if isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input"
            field.widget.attrs.setdefault("class", css)


class RegistrationForm(StyledFormMixin, forms.ModelForm):
    """
    Collects the account details. The graphical password is enrolled on the
    next page. The recovery password is hashed with Django's password hasher
    and is only used to confirm sensitive actions.
    """

    recovery_password = forms.CharField(
        label="Recovery password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Used only to confirm sensitive changes such as changing your graphical password. "
        "At least 8 characters, not entirely numeric and not a common password.",
    )
    recovery_password_confirm = forms.CharField(
        label="Confirm recovery password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    accept_terms = forms.BooleanField(label="I understand this is an academic demonstration system.", required=True)

    class Meta:
        model = User
        fields = ["full_name", "email", "username", "mobile_number"]
        field_classes = {"username": UsernameField}
        labels = {"full_name": "Full name", "email": "E-mail address", "mobile_number": "Mobile number (optional)"}
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "e.g. Asha Kumar"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@example.com"}),
            "username": forms.TextInput(attrs={"autocomplete": "username", "placeholder": "Choose a username"}),
            "mobile_number": forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "+919876543210"}),
        }

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 3:
            raise forms.ValidationError("Please enter your full name (at least 3 characters).")
        return name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this e-mail address already exists.")
        return email

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if len(username) < 4:
            raise forms.ValidationError("Username must be at least 4 characters long.")
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get("recovery_password")
        confirm = cleaned.get("recovery_password_confirm")
        if password and confirm and password != confirm:
            self.add_error("recovery_password_confirm", "The two recovery passwords do not match.")
        if password:
            # Build a temporary user so similarity checks (e.g. password == username) work.
            temp_user = User(
                username=cleaned.get("username", ""),
                email=cleaned.get("email", ""),
                full_name=cleaned.get("full_name", ""),
            )
            try:
                password_validation.validate_password(password, temp_user)
            except forms.ValidationError as error:
                self.add_error("recovery_password", error)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["recovery_password"])  # hashed (PBKDF2)
        if commit:
            user.save()
        return user


class ProfileForm(StyledFormMixin, forms.ModelForm):
    """Users can update their name, e-mail and mobile number."""

    class Meta:
        model = User
        fields = ["full_name", "email", "mobile_number"]
        labels = {"full_name": "Full name", "email": "E-mail address", "mobile_number": "Mobile number"}

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An account with this e-mail address already exists.")
        return email

    def clean_mobile_number(self):
        value = self.cleaned_data.get("mobile_number", "").strip()
        if value:
            mobile_number_validator(value)
        return value


class RecoveryRequestForm(StyledFormMixin, forms.Form):
    email = forms.EmailField(
        label="Registered e-mail address",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@example.com"}),
    )


class RecoveryPasswordConfirmForm(StyledFormMixin, forms.Form):
    """Asks for the recovery password before a credential change."""

    recovery_password = forms.CharField(
        label="Recovery password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_recovery_password(self):
        password = self.cleaned_data["recovery_password"]
        if not self.user.check_password(password):
            raise forms.ValidationError("The recovery password is incorrect.")
        return password
