from django.contrib.auth import get_user_model
from django.urls import reverse

from common.testing import MediaTestCase, audio_file
from music.models import MusicTrack

User = get_user_model()


class RegistrationTests(MediaTestCase):
    def test_register_page_loads(self):
        self.assertEqual(self.client.get(reverse("accounts:register")).status_code, 200)

    def test_register_creates_user_and_redirects_to_login(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "newbie", "name": "Newbie", "bio": "", "is_artist": "on",
            "password1": "a-Strong-pass-123", "password2": "a-Strong-pass-123",
        })
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(username="newbie")
        self.assertTrue(user.is_artist)
        self.assertNotEqual(user.password, "a-Strong-pass-123")

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "newbie", "name": "Newbie",
            "password1": "a-Strong-pass-123", "password2": "different-pass-456",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newbie").exists())


class AuthTests(MediaTestCase):
    def setUp(self):
        self.user = self.make_user("listener")

    def test_login_page_loads(self):
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 200)

    def test_login_redirects_to_music(self):
        response = self.client.post(reverse("accounts:login"), {"username": "listener", "password": "password"})
        self.assertRedirects(response, reverse("music:track_list"))

    def test_login_with_wrong_password_fails(self):
        response = self.client.post(reverse("accounts:login"), {"username": "listener", "password": "nope"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post(self):
        self.login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_anonymous_users_are_redirected_to_login(self):
        for name in ["music:track_list", "music:track_search", "music:track_upload",
                     "playlists:playlist_list", "playlists:playlist_create",
                     "accounts:profile", "accounts:profile_edit"]:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertTrue(response.url.startswith(reverse("accounts:login")), name)


class ProfileTests(MediaTestCase):
    def setUp(self):
        self.user = self.make_user("listener", bio="Original bio")
        self.login(self.user)

    def test_profile_page_loads(self):
        self.assertContains(self.client.get(reverse("accounts:profile")), "Original bio")

    def test_edit_form_is_prefilled_with_current_bio(self):
        self.assertContains(self.client.get(reverse("accounts:profile_edit")), "Original bio")

    def test_edit_profile(self):
        response = self.client.post(reverse("accounts:profile_edit"), {
            "username": "listener", "email": "me@example.com", "name": "New Name", "bio": "New bio",
        })
        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        self.assertEqual((self.user.name, self.user.bio), ("New Name", "New bio"))


class UserDeletionTests(MediaTestCase):
    def test_deleting_artist_deletes_tracks_and_files(self):
        artist = self.make_user("artist", is_artist=True)
        track = MusicTrack.objects.create(title="T", genre="g", artist=artist, audio_file=audio_file())
        storage, name = track.audio_file.storage, track.audio_file.name
        self.assertTrue(storage.exists(name))
        artist.delete()
        self.assertFalse(MusicTrack.objects.exists())
        self.assertFalse(storage.exists(name))
