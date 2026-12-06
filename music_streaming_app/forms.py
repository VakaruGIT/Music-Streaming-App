from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User,MusicTrack,Playlist
from django.contrib.auth.models import Group

class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "name", "bio", "is_artist")

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            group_name = "Artist" if user.is_artist else "User"
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)
        return user


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email", "name", "bio")


class MusicTrackForm(forms.ModelForm):
    class Meta:
        model = MusicTrack
        fields = ("title","genre", "audio_file")

class PlaylistForm(forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ("name",)

class PlaylistUpdateForm(forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ("name",)