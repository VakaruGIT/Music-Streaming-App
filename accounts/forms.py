from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from common.forms import BootstrapFormMixin

from .models import User


class RegistrationForm(BootstrapFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "name", "bio", "is_artist")
        labels = {"is_artist": "I am an artist"}
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email", "name", "bio")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}
