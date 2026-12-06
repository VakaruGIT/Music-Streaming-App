import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings


def audio_file(name="song.mp3"):
    return SimpleUploadedFile(name, b"ID3", content_type="audio/mpeg")


class MediaTestCase(TestCase):
    """TestCase that stores uploads in a throwaway MEDIA_ROOT."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp()
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    def make_user(self, username, *, is_artist=False, **extra):
        return get_user_model().objects.create_user(
            username=username, name=username.title(), password="password", is_artist=is_artist, **extra
        )

    def login(self, user):
        self.client.force_login(user)
