from django.urls import reverse

from common.testing import MediaTestCase, audio_file
from music.models import MusicTrack

from .models import Playlist


class PlaylistTests(MediaTestCase):
    def setUp(self):
        self.owner = self.make_user("owner")
        self.stranger = self.make_user("stranger")
        artist = self.make_user("artist", is_artist=True)
        self.track = MusicTrack.objects.create(title="Song A", genre="pop", artist=artist, audio_file=audio_file())
        self.track2 = MusicTrack.objects.create(title="Song B", genre="pop", artist=artist, audio_file=audio_file())
        self.playlist = Playlist.objects.create(name="Mine", user=self.owner)

    def test_list_shows_only_own_playlists(self):
        Playlist.objects.create(name="Not mine", user=self.stranger)
        self.login(self.owner)
        names = [p.name for p in self.client.get(reverse("playlists:playlist_list")).context["playlists"]]
        self.assertEqual(names, ["Mine"])

    def test_create_playlist_with_tracks(self):
        self.login(self.owner)
        response = self.client.post(reverse("playlists:playlist_create"), {"name": "Mix", "tracks": [self.track.id]})
        playlist = Playlist.objects.get(name="Mix")
        self.assertRedirects(response, reverse("playlists:playlist_detail", args=[playlist.id]))
        self.assertEqual(playlist.user, self.owner)
        self.assertEqual(list(playlist.tracks.all()), [self.track])

    def test_create_requires_name(self):
        self.login(self.owner)
        response = self.client.post(reverse("playlists:playlist_create"), {"name": ""})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Playlist.objects.count(), 1)

    def test_detail_page(self):
        self.playlist.tracks.add(self.track)
        self.login(self.owner)
        self.assertContains(self.client.get(reverse("playlists:playlist_detail", args=[self.playlist.id])), "Song A")

    def test_edit_playlist_renames_and_replaces_tracks(self):
        self.playlist.tracks.add(self.track)
        self.login(self.owner)
        response = self.client.post(reverse("playlists:playlist_edit", args=[self.playlist.id]),
                                    {"name": "Renamed", "tracks": [self.track2.id]})
        self.assertRedirects(response, reverse("playlists:playlist_detail", args=[self.playlist.id]))
        self.playlist.refresh_from_db()
        self.assertEqual(self.playlist.name, "Renamed")
        self.assertEqual(list(self.playlist.tracks.all()), [self.track2])

    def test_add_and_remove_track(self):
        self.login(self.owner)
        self.client.post(reverse("playlists:playlist_add_track", args=[self.playlist.id, self.track.id]))
        self.assertEqual(self.playlist.tracks.count(), 1)
        self.client.post(reverse("playlists:playlist_remove_track", args=[self.playlist.id, self.track.id]))
        self.assertEqual(self.playlist.tracks.count(), 0)

    def test_delete_requires_post(self):
        self.login(self.owner)
        self.assertEqual(self.client.get(reverse("playlists:playlist_delete", args=[self.playlist.id])).status_code, 405)

    def test_delete_playlist(self):
        self.login(self.owner)
        response = self.client.post(reverse("playlists:playlist_delete", args=[self.playlist.id]))
        self.assertRedirects(response, reverse("playlists:playlist_list"))
        self.assertFalse(Playlist.objects.filter(id=self.playlist.id).exists())

    def test_strangers_get_404_for_every_action(self):
        self.login(self.stranger)
        pid, tid = self.playlist.id, self.track.id
        self.assertEqual(self.client.get(reverse("playlists:playlist_detail", args=[pid])).status_code, 404)
        self.assertEqual(self.client.get(reverse("playlists:playlist_edit", args=[pid])).status_code, 404)
        self.assertEqual(self.client.post(reverse("playlists:playlist_delete", args=[pid])).status_code, 404)
        self.assertEqual(self.client.post(reverse("playlists:playlist_add_track", args=[pid, tid])).status_code, 404)
        self.assertEqual(self.client.post(reverse("playlists:playlist_remove_track", args=[pid, tid])).status_code, 404)
        self.assertTrue(Playlist.objects.filter(id=pid).exists())
