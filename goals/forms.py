"""Forms for authentication and goal CRUD.

The forms are where most user input validation happens. Django renders the
validation errors automatically in the templates, which gives us free, useful
error messages.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Goal


class SignUpForm(UserCreationForm):
    """Registration form: username + email + password (twice)."""

    email = forms.EmailField(
        required=True, help_text="Used only to contact you about your account."
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self) -> str:
        """Reject duplicate email addresses with a clear message."""
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit: bool = True) -> User:
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class GoalForm(forms.ModelForm):
    """Create / edit form for a Goal.

    ``topic`` validation is handled by the model validator
    (``validate_topic_name``) which Django runs automatically through the
    ModelForm. ``clean_target_date`` adds an extra friendly check.
    """

    class Meta:
        model = Goal
        fields = ("topic", "description", "target_date", "status")
        widgets = {
            "target_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_topic(self) -> str:
        """Trim surrounding spaces so 'Django ' and 'Django' are the same."""
        return self.cleaned_data["topic"].strip()

    def clean_target_date(self):
        """Warn (not block) if the date is far in the past / future.

        Past dates are allowed on purpose: an old goal with a past target date
        is exactly what shows the "overdue" label.
        """
        target_date = self.cleaned_data["target_date"]
        today = timezone.localdate()
        if target_date.year > today.year + 10:
            raise forms.ValidationError("Target date is too far in the future.")
        return target_date
