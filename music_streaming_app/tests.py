from django.test import TestCase, Client
from django.urls import resolve, reverse
from django.contrib.auth.views import LogoutView
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

from .models import *
from .views import *
from .urls import *

# models.py

class TestUserModel(TestCase):
    def test_user_creation(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.is_artist == False

    def test_user_password_hashing(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        assert user.password != "password"  # password should be hashed

    def test_user_delete_cascade(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        music_track = MusicTrack.objects.create(title="Test Track", artist=user, audio_file="test.mp3")
        user.delete()
        assert MusicTrack.objects.filter(id=music_track.id).exists() == False

class TestMusicTrackModel(TestCase):
    def test_music_track_creation(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        music_track = MusicTrack.objects.create(title="Test Track", artist=user, audio_file="test.mp3")
        assert music_track.title == "Test Track"
        assert music_track.artist == user
        assert music_track.audio_file == "test.mp3"

    def test_music_track_delete_file(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        name = default_storage.save("audio_files/delete_me.mp3", ContentFile(b"ID3"))
        music_track = MusicTrack.objects.create(title="Test Track", artist=user, audio_file=name)
        music_track.delete()
        assert default_storage.exists(name) == False

class TestPlaylistModel(TestCase):
    def test_playlist_creation(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        playlist = Playlist.objects.create(name="Test Playlist", user=user)
        assert playlist.name == "Test Playlist"
        assert playlist.user == user

    def test_playlist_add_track(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        playlist = Playlist.objects.create(name="Test Playlist", user=user)
        music_track = MusicTrack.objects.create(title="Test Track", artist=user, audio_file="test.mp3")
        playlist.tracks.add(music_track)
        assert playlist.tracks.count() == 1

    def test_playlist_remove_track(self):
        user = User.objects.create_user(username="testuser", email="test@example.com", password="password")
        playlist = Playlist.objects.create(name="Test Playlist", user=user)
        music_track = MusicTrack.objects.create(title="Test Track", artist=user, audio_file="test.mp3")
        playlist.tracks.add(music_track)
        playlist.tracks.remove(music_track)
        assert playlist.tracks.count() == 0

# views.py

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
import shutil, tempfile

TEST_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class TestViews(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEST_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testuser", name="Test User", password="password")
        self.artist = User.objects.create_user(username="artist", name="Artist", password="password", is_artist=True)
        self.other = User.objects.create_user(username="other", name="Other", password="password", is_artist=True)
        self.track = MusicTrack.objects.create(title="Test Track", artist=self.artist, audio_file="test.mp3", genre="pop")

    def login(self, user):
        self.client.login(username=user.username, password="password")

    # public pages
    def test_register_view(self):
        assert self.client.get(reverse("register")).status_code == 200

    def test_login_view(self):
        assert self.client.get(reverse("login")).status_code == 200

    # authentication required
    def test_anonymous_user_is_redirected_to_login(self):
        for name, args in [("home-page", []), ("music_page", []), ("profile", []),
                           ("playlists_page", []), ("music_upload", []), ("create_playlist", [])]:
            response = self.client.get(reverse(name, args=args))
            assert response.status_code == 302, name
            assert response.url.startswith(reverse("login")), name

    def test_home_page_view(self):
        self.login(self.user)
        assert self.client.get(reverse("home-page")).status_code == 200

    def test_music_page_view(self):
        self.login(self.user)
        assert self.client.get(reverse("music_page")).status_code == 200

    # music
    def test_upload_page_for_artist(self):
        self.login(self.artist)
        assert self.client.get(reverse("music_upload")).status_code == 200

    def test_upload_forbidden_for_non_artist(self):
        self.login(self.user)
        assert self.client.get(reverse("music_upload")).status_code == 403

    def test_upload_rejects_non_audio_file(self):
        self.login(self.artist)
        bad = SimpleUploadedFile("evil.html", b"<script>alert(1)</script>", content_type="text/html")
        response = self.client.post(reverse("music_upload"), {"title": "x", "genre": "y", "audio_file": bad})
        assert response.status_code == 200  # form re-rendered with an error
        assert not MusicTrack.objects.filter(title="x").exists()

    def test_upload_accepts_audio_file(self):
        self.login(self.artist)
        song = SimpleUploadedFile("song.mp3", b"ID3", content_type="audio/mpeg")
        response = self.client.post(reverse("music_upload"), {"title": "New", "genre": "rock", "audio_file": song})
        assert response.status_code == 302
        assert MusicTrack.objects.filter(title="New", artist=self.artist).exists()

    def test_edit_own_track(self):
        self.login(self.artist)
        assert self.client.get(reverse("music_edit", args=[self.track.id])).status_code == 200

    def test_edit_other_artists_track_forbidden(self):
        self.login(self.other)
        assert self.client.get(reverse("music_edit", args=[self.track.id])).status_code == 403

    def test_edit_missing_track_returns_404(self):
        self.login(self.artist)
        assert self.client.get(reverse("music_edit", args=[9999])).status_code == 404

    def test_delete_track_requires_post(self):
        self.login(self.artist)
        assert self.client.get(reverse("music_delete", args=[self.track.id])).status_code == 405
        assert MusicTrack.objects.filter(id=self.track.id).exists()

    def test_delete_own_track(self):
        self.login(self.artist)
        response = self.client.post(reverse("music_delete", args=[self.track.id]))
        assert response.status_code == 302
        assert not MusicTrack.objects.filter(id=self.track.id).exists()

    def test_delete_other_artists_track_forbidden(self):
        self.login(self.other)
        assert self.client.post(reverse("music_delete", args=[self.track.id])).status_code == 403
        assert MusicTrack.objects.filter(id=self.track.id).exists()

    # playlists
    def test_create_playlist_view(self):
        self.login(self.user)
        assert self.client.get(reverse("create_playlist")).status_code == 200

    def test_create_playlist_with_tracks(self):
        self.login(self.user)
        response = self.client.post(reverse("create_playlist"), {"name": "Mix", "tracks": [self.track.id]})
        playlist = Playlist.objects.get(name="Mix")
        assert response.status_code == 302
        assert list(playlist.tracks.all()) == [self.track]

    def test_playlist_page_view(self):
        playlist = Playlist.objects.create(name="Test Playlist", user=self.user)
        self.login(self.user)
        assert self.client.get(reverse("playlist_page", args=[playlist.id])).status_code == 200

    def test_other_users_playlist_not_visible(self):
        playlist = Playlist.objects.create(name="Private", user=self.user)
        self.login(self.other)
        assert self.client.get(reverse("playlist_page", args=[playlist.id])).status_code == 404
        assert self.client.post(reverse("delete_playlist", args=[playlist.id])).status_code == 404
        assert Playlist.objects.filter(id=playlist.id).exists()

    def test_edit_playlist_view(self):
        playlist = Playlist.objects.create(name="Test Playlist", user=self.user)
        self.login(self.user)
        response = self.client.post(reverse("edit_playlist", args=[playlist.id]),
                                    {"name": "Updated Playlist", "tracks": [self.track.id]})
        playlist.refresh_from_db()
        assert response.status_code == 302
        assert playlist.name == "Updated Playlist"
        assert list(playlist.tracks.all()) == [self.track]

    def test_add_and_remove_track(self):
        playlist = Playlist.objects.create(name="P", user=self.user)
        self.login(self.user)
        self.client.post(reverse("add_to_playlist", args=[playlist.id, self.track.id]))
        assert playlist.tracks.count() == 1
        self.client.post(reverse("remove_song_from_playlist", args=[playlist.id, self.track.id]))
        assert playlist.tracks.count() == 0

    def test_delete_playlist_requires_post(self):
        playlist = Playlist.objects.create(name="Test Playlist", user=self.user)
        self.login(self.user)
        assert self.client.get(reverse("delete_playlist", args=[playlist.id])).status_code == 405

    def test_delete_playlist_view(self):
        playlist = Playlist.objects.create(name="Test Playlist", user=self.user)
        self.login(self.user)
        response = self.client.post(reverse("delete_playlist", args=[playlist.id]))
        assert response.status_code == 302
        assert not Playlist.objects.filter(id=playlist.id).exists()

    def test_logout_requires_post_and_logs_out(self):
        self.login(self.user)
        assert self.client.post(reverse("logout")).status_code == 302
        assert self.client.get(reverse("home-page")).status_code == 302

# urls.py
class TestUrls(TestCase):

    def setUp(self):
        self.client = Client()

    def test_register_url(self):
        url = reverse("register")
        self.assertEqual(resolve(url).func, register)

    def test_login_url(self):
        url = reverse("login")
        self.assertEqual(resolve(url).func, login)

    def test_logout_url(self):
        url = reverse("logout")
        self.assertEqual(resolve(url).func.view_class, LogoutView)

    def test_home_page_url(self):
        url = reverse("home-page")
        self.assertEqual(resolve(url).func, home_page)

    def test_profile_url(self):
        url = reverse("profile")
        self.assertEqual(resolve(url).func, profile)

    def test_profile_edit_url(self):
        url = reverse("profile_edit")
        self.assertEqual(resolve(url).func, profile_edit)

    def test_edit_profile_redirect_url(self):
        url = reverse("edit_profile_redirect")
        self.assertEqual(resolve(url).func, edit_profile_redirect)

    def test_music_page_url(self):
        url = reverse("music_page")
        self.assertEqual(resolve(url).func, music_page)

    def test_music_upload_url(self):
        url = reverse("music_upload")
        self.assertEqual(resolve(url).func, upload_music_track)

    def test_music_edit_url(self):
        music_track_id = 1
        url = reverse("music_edit", args=[music_track_id])
        self.assertEqual(resolve(url).func, music_edit)

    def test_music_delete_url(self):
        music_track_id = 1
        url = reverse("music_delete", args=[music_track_id])
        self.assertEqual(resolve(url).func, music_delete)

    def test_music_search_url(self):
        url = reverse("music_search")
        self.assertEqual(resolve(url).func, music_search_page)

    def test_music_search_results_url(self):
        url = reverse("music_search_results")
        self.assertEqual(resolve(url).func, music_search_results)

    def test_playlists_page_url(self):
        url = reverse("playlists_page")
        self.assertEqual(resolve(url).func, playlists_page)

    def test_create_playlist_url(self):
        url = reverse("create_playlist")
        self.assertEqual(resolve(url).func, create_playlist)

    def test_playlist_page_url(self):
        playlist_id = 1
        url = reverse("playlist_page", args=[playlist_id])
        self.assertEqual(resolve(url).func, playlist_page)

    def test_delete_playlist_url(self):
        playlist_id = 1
        url = reverse("delete_playlist", args=[playlist_id])
        self.assertEqual(resolve(url).func, delete_playlist)

    def test_edit_playlist_url(self):
        playlist_id = 1
        url = reverse("edit_playlist", args=[playlist_id])
        self.assertEqual(resolve(url).func, edit_playlist)

    def test_add_to_playlist_url(self):
        url = reverse("add_to_playlist", args=[1, 1])
        self.assertEqual(resolve(url).func, add_to_playlist)

    def test_remove_song_from_playlist_url(self):
        url = reverse("remove_song_from_playlist", args=[1, 1])
        self.assertEqual(resolve(url).func, remove_song_from_playlist)
