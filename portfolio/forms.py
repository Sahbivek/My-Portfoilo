from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot field: real visitors never see or fill it, bots usually do.
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "body"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": " ", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": " ", "autocomplete": "email"}),
            "subject": forms.TextInput(attrs={"placeholder": " "}),
            "body": forms.Textarea(attrs={"placeholder": " ", "rows": 5}),
        }

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if len(body) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return body


class HireForm(ContactForm):
    """Hire request: same honeypot and checks, plus project details."""

    class Meta(ContactForm.Meta):
        fields = ["name", "email", "company", "engagement", "budget", "timeline", "body"]

    def __init__(self, *args, profile=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profile = profile
        self.fields["engagement"].required = True

    def clean_engagement(self):
        value = self.cleaned_data["engagement"].strip()
        allowed = self.profile.engagements_list if self.profile else []
        if allowed and value not in allowed:
            raise forms.ValidationError("Please choose a type of work.")
        return value

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if len(body) < 10:
            raise forms.ValidationError("Tell me a little about the project (at least 10 characters).")
        return body
