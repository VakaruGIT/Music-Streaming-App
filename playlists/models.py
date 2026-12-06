from django.conf import settings
from django.db import models

from music.models import MusicTrack


class Playlist(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="playlists")
    tracks = models.ManyToManyField(MusicTrack, related_name="playlists", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} by {self.user.name}"
