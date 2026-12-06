from django import forms

from common.forms import BootstrapFormMixin

from .models import Playlist


class PlaylistForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ("name", "tracks")
        widgets = {"tracks": forms.CheckboxSelectMultiple}
