from django import forms


class IdentifierForm(forms.Form):
    """First step of graphical login: who is signing in?"""

    identifier = forms.CharField(
        label="Username or e-mail",
        max_length=254,
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-lg",
                "autocomplete": "username",
                "placeholder": "Username or e-mail address",
                "autofocus": True,
            }
        ),
    )

    def clean_identifier(self):
        return self.cleaned_data["identifier"].strip()
