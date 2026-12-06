from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from music.models import MusicTrack

from .forms import PlaylistForm
from .models import Playlist


def _get_own_playlist(request, playlist_id):
    """Playlists are private: other users get a 404, not a hint that it exists."""
    return get_object_or_404(Playlist, id=playlist_id, user=request.user)


@login_required
def playlist_list(request):
    playlists = request.user.playlists.prefetch_related("tracks__artist")
    return render(request, "playlists/playlist_list.html", {"playlists": playlists})


@login_required
def playlist_detail(request, playlist_id):
    playlist = _get_own_playlist(request, playlist_id)
    tracks = playlist.tracks.select_related("artist")
    return render(request, "playlists/playlist_detail.html", {"playlist": playlist, "tracks": tracks})


@login_required
def playlist_create(request):
    form = PlaylistForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        playlist = form.save(commit=False)
        playlist.user = request.user
        playlist.save()
        form.save_m2m()
        messages.success(request, f"Created “{playlist.name}”.")
        return redirect("playlists:playlist_detail", playlist_id=playlist.id)
    return render(request, "playlists/playlist_form.html", {"form": form, "title": "New playlist"})


@login_required
def playlist_edit(request, playlist_id):
    playlist = _get_own_playlist(request, playlist_id)
    form = PlaylistForm(request.POST or None, instance=playlist)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Playlist updated.")
        return redirect("playlists:playlist_detail", playlist_id=playlist.id)
    return render(request, "playlists/playlist_form.html", {"form": form, "title": f"Edit “{playlist.name}”"})


@login_required
@require_POST
def playlist_delete(request, playlist_id):
    playlist = _get_own_playlist(request, playlist_id)
    playlist.delete()
    messages.success(request, f"Deleted “{playlist.name}”.")
    return redirect("playlists:playlist_list")


@login_required
@require_POST
def playlist_add_track(request, playlist_id, track_id):
    playlist = _get_own_playlist(request, playlist_id)
    playlist.tracks.add(get_object_or_404(MusicTrack, id=track_id))
    return redirect("playlists:playlist_detail", playlist_id=playlist.id)


@login_required
@require_POST
def playlist_remove_track(request, playlist_id, track_id):
    playlist = _get_own_playlist(request, playlist_id)
    playlist.tracks.remove(get_object_or_404(MusicTrack, id=track_id))
    return redirect("playlists:playlist_detail", playlist_id=playlist.id)
