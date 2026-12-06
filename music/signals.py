from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import MusicTrack


@receiver(post_delete, sender=MusicTrack)
def delete_audio_file(sender, instance, **kwargs):
    """Remove the audio file from storage whenever a track is deleted,
    including when its artist's account is deleted (cascade)."""
    if instance.audio_file:
        instance.audio_file.delete(save=False)
