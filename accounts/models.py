from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """A listener, or an artist when ``is_artist`` is set."""

    name = models.CharField(max_length=100, unique=True)
    bio = models.TextField(blank=True)
    is_artist = models.BooleanField(default=False)

    def __str__(self):
        return self.username
