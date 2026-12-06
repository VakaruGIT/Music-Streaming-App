from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

AUDIO_EXTENSIONS = ["mp3", "wav", "ogg", "flac", "m4a"]


class MusicTrack(models.Model):
    title = models.CharField(max_length=100)
    artist = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tracks")
    audio_file = models.FileField(upload_to="audio_files/", validators=[FileExtensionValidator(AUDIO_EXTENSIONS)])
    genre = models.CharField(max_length=50)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.title} by {self.artist.name} ({self.genre})"

    def can_edit(self, user):
        return user == self.artist or user.is_superuser
