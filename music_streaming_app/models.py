from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator

AUDIO_EXTENSIONS = ["mp3", "wav", "ogg", "flac", "m4a"]

class User(AbstractUser):
    name = models.CharField(max_length=100, unique=True)
    bio = models.TextField()
    is_artist = models.BooleanField(default=False)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.username

    def delete(self, *args, **kwargs):
        # Delete tracks one by one so each MusicTrack.delete() also removes its audio file.
        for track in self.tracks.all():
            track.delete()
        super().delete(*args, **kwargs)


class MusicTrack(models.Model):
    title = models.CharField(max_length=100)
    artist = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tracks')
    audio_file = models.FileField(upload_to='audio_files/', validators=[FileExtensionValidator(AUDIO_EXTENSIONS)])
    genre = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.title} by {self.artist.name} ({self.genre})"

    def delete(self, *args, **kwargs):
        self.audio_file.delete(save=False)
        super().delete(*args, **kwargs)


class Playlist(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='playlists')
    tracks = models.ManyToManyField(MusicTrack, related_name='playlists')

    def __str__(self):
        return f"{self.name} by {self.user.name}"

    def add_track(self, track):
        self.tracks.add(track)
        self.save()

    def remove_track(self, track):
        self.tracks.remove(track)
        self.save()

    def clear(self):
        self.tracks.clear()
        self.save()

    def delete(self, *args, **kwargs):
        self.tracks.clear()
        super().delete(*args, **kwargs)