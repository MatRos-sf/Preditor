from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from prediction.models import WorkTeam


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    team = forms.ChoiceField(choices=WorkTeam.choices, required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")

        if email and User.objects.filter(email=email).exists():
            self.add_error("email", "An account with this email already exists.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
