from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from common.testing import MediaTestCase, audio_file

from .models import MusicTrack


class MusicTestCase(MediaTestCase):
    def setUp(self):
        self.listener = self.make_user("listener")
        self.artist = self.make_user("artist", is_artist=True)
        self.other_artist = self.make_user("other", is_artist=True)
        self.track = MusicTrack.objects.create(title="Test Track", genre="pop", artist=self.artist, audio_file=audio_file())


class TrackListAndSearchTests(MusicTestCase):
    def test_track_list_shows_tracks(self):
        self.login(self.listener)
        self.assertContains(self.client.get(reverse("music:track_list")), "Test Track")

    def test_search_by_title_artist_and_genre(self):
        MusicTrack.objects.create(title="Other Song", genre="jazz", artist=self.other_artist, audio_file=audio_file())
        self.login(self.listener)
        url = reverse("music:track_search")
        for params, expected in [({"title": "test"}, ["Test Track"]),
                                 ({"artist": "other"}, ["Other Song"]),
                                 ({"genre": "jazz"}, ["Other Song"])]:
            tracks = self.client.get(url, params).context["tracks"]
            self.assertEqual([t.title for t in tracks], expected, params)

    def test_search_without_query_shows_no_results_list(self):
        self.login(self.listener)
        self.assertIsNone(self.client.get(reverse("music:track_search")).context["tracks"])


class UploadTests(MusicTestCase):
    def test_artist_can_open_upload_page(self):
        self.login(self.artist)
        self.assertEqual(self.client.get(reverse("music:track_upload")).status_code, 200)

    def test_listener_cannot_upload(self):
        self.login(self.listener)
        self.assertEqual(self.client.get(reverse("music:track_upload")).status_code, 403)

    def test_upload_audio_file(self):
        self.login(self.artist)
        response = self.client.post(reverse("music:track_upload"),
                                    {"title": "New", "genre": "rock", "audio_file": audio_file("new.mp3")})
        self.assertRedirects(response, reverse("music:track_list"))
        self.assertTrue(MusicTrack.objects.filter(title="New", artist=self.artist).exists())

    def test_upload_rejects_non_audio_file(self):
        self.login(self.artist)
        evil = SimpleUploadedFile("evil.html", b"<script>alert(1)</script>", content_type="text/html")
        response = self.client.post(reverse("music:track_upload"), {"title": "x", "genre": "y", "audio_file": evil})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(MusicTrack.objects.filter(title="x").exists())


class EditAndDeleteTests(MusicTestCase):
    def test_artist_can_edit_own_track(self):
        self.login(self.artist)
        response = self.client.post(reverse("music:track_edit", args=[self.track.id]), {"title": "Renamed", "genre": "pop"})
        self.assertRedirects(response, reverse("music:track_list"))
        self.track.refresh_from_db()
        self.assertEqual(self.track.title, "Renamed")

    def test_other_artist_cannot_edit(self):
        self.login(self.other_artist)
        self.assertEqual(self.client.get(reverse("music:track_edit", args=[self.track.id])).status_code, 403)

    def test_superuser_can_edit_any_track(self):
        self.login(self.make_user("boss", is_superuser=True))
        self.assertEqual(self.client.get(reverse("music:track_edit", args=[self.track.id])).status_code, 200)

    def test_missing_track_returns_404(self):
        self.login(self.artist)
        self.assertEqual(self.client.get(reverse("music:track_edit", args=[9999])).status_code, 404)

    def test_delete_requires_post(self):
        self.login(self.artist)
        self.assertEqual(self.client.get(reverse("music:track_delete", args=[self.track.id])).status_code, 405)
        self.assertTrue(MusicTrack.objects.filter(id=self.track.id).exists())

    def test_artist_can_delete_own_track_and_file_is_removed(self):
        storage, name = self.track.audio_file.storage, self.track.audio_file.name
        self.login(self.artist)
        response = self.client.post(reverse("music:track_delete", args=[self.track.id]))
        self.assertRedirects(response, reverse("music:track_list"))
        self.assertFalse(MusicTrack.objects.filter(id=self.track.id).exists())
        self.assertFalse(storage.exists(name))

    def test_other_artist_cannot_delete(self):
        self.login(self.other_artist)
        self.assertEqual(self.client.post(reverse("music:track_delete", args=[self.track.id])).status_code, 403)
        self.assertTrue(MusicTrack.objects.filter(id=self.track.id).exists())
