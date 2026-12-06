from django import forms

from common.forms import BootstrapFormMixin

from .models import AUDIO_EXTENSIONS, MusicTrack


class TrackForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MusicTrack
        fields = ("title", "genre", "audio_file")
        help_texts = {"audio_file": "Allowed formats: " + ", ".join(AUDIO_EXTENSIONS)}
