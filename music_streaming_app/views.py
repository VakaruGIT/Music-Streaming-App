from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import MusicTrackForm, PlaylistUpdateForm, UserRegistrationForm, UserUpdateForm
from .models import MusicTrack, Playlist


def _get_own_track(request, music_track_id):
    """Return the track if the current user is its artist (or a superuser)."""
    track = get_object_or_404(MusicTrack, id=music_track_id)
    if track.artist != request.user and not request.user.is_superuser:
        raise PermissionDenied
    return track


def _get_own_playlist(request, playlist_id):
    """Return the playlist if it belongs to the current user."""
    return get_object_or_404(Playlist, id=playlist_id, user=request.user)


################## REGISTER, LOGIN ##################
# Logout is handled by django.contrib.auth.views.LogoutView (see urls.py).

def register(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserRegistrationForm()
    return render(request, "register.html", {"form": form})

def login(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                return redirect("home-page")
    else:
        form = AuthenticationForm()
    return render(request, "login.html", {"form": form})

################## HOME PAGE ##################

@login_required
def home_page(request):
    music_tracks = MusicTrack.objects.select_related("artist")
    return render(request, "home-page.html", {"music_tracks": music_tracks})

################## PROFILE ##################

@login_required
def profile(request):
    return render(request, "user_profile.html", {"user": request.user})

@login_required
def profile_edit(request):
    user = request.user
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = UserUpdateForm(instance=user)
    return render(request, "user_profile_edit.html", {"form": form, "user": user})

@login_required
def edit_profile_redirect(request):
    return redirect("profile_edit")

################## MUSIC ##################

@login_required
def upload_music_track(request):
    if not request.user.is_artist:
        raise PermissionDenied
    if request.method == "POST":
        form = MusicTrackForm(request.POST, request.FILES)
        if form.is_valid():
            music_track = form.save(commit=False)
            music_track.artist = request.user
            music_track.save()
            return redirect("music_page")
    else:
        form = MusicTrackForm()
    return render(request, "music_upload.html", {"form": form})

@login_required
def music_page(request):
    music_tracks = MusicTrack.objects.select_related("artist")
    playlists = Playlist.objects.filter(user=request.user)
    return render(request, "music_page.html", {"music_tracks": music_tracks, "playlists": playlists})

@login_required
def music_edit(request, music_track_id):
    music_track = _get_own_track(request, music_track_id)
    if request.method == "POST":
        form = MusicTrackForm(request.POST, request.FILES, instance=music_track)
        if form.is_valid():
            form.save()
            return redirect("music_page")
    else:
        form = MusicTrackForm(instance=music_track)
    return render(request, "music_edit.html", {"form": form, "music_track": music_track})

@login_required
@require_POST
def music_delete(request, music_track_id):
    _get_own_track(request, music_track_id).delete()
    return redirect("music_page")

@login_required
def music_search_page(request):
    return render(request, "music_search.html")

@login_required
def music_search_results(request):
    song_name = request.GET.get("song_name")
    artist_name = request.GET.get("artist_name")
    genre = request.GET.get("genre")

    songs = MusicTrack.objects.select_related("artist")

    if song_name:
        songs = songs.filter(title__icontains=song_name)
    if artist_name:
        songs = songs.filter(artist__name__icontains=artist_name)
    if genre:
        songs = songs.filter(genre__icontains=genre)

    return render(request, "music_search_results.html", {"songs": songs})

################## PLAYLIST ##################

@login_required
def playlists_page(request):
    playlists = Playlist.objects.filter(user=request.user).order_by("-id")
    return render(request, "playlists_page.html", {"playlists": playlists})

@login_required
def playlist_page(request, playlist_id):
    current_playlist = _get_own_playlist(request, playlist_id)
    tracks = current_playlist.tracks.select_related("artist")
    return render(request, "playlist_page.html", {"current_playlist": current_playlist, "tracks": tracks})

@login_required
def create_playlist(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if name:
            playlist = Playlist.objects.create(name=name, user=request.user)
            track_ids = request.POST.getlist("tracks")
            playlist.tracks.add(*MusicTrack.objects.filter(id__in=track_ids))
            return redirect("playlist_page", playlist_id=playlist.id)

    music_tracks = MusicTrack.objects.select_related("artist")
    return render(request, "create_playlist.html", {"music_tracks": music_tracks})

@login_required
def edit_playlist(request, playlist_id):
    playlist = _get_own_playlist(request, playlist_id)
    tracks = MusicTrack.objects.select_related("artist")
    playlist_tracks = playlist.tracks.all()
    if request.method == "POST":
        form = PlaylistUpdateForm(request.POST, instance=playlist)
        if form.is_valid():
            form.save()
            track_ids = request.POST.getlist("tracks")
            playlist.tracks.set(MusicTrack.objects.filter(id__in=track_ids))
            return redirect("playlist_page", playlist_id=playlist.id)
    else:
        form = PlaylistUpdateForm(instance=playlist)
    return render(request, "edit_playlist.html", {"form": form, "playlist": playlist, "tracks": tracks, "playlist_tracks": playlist_tracks})

@login_required
@require_POST
def remove_song_from_playlist(request, playlist_id, song_id):
    playlist = _get_own_playlist(request, playlist_id)
    playlist.tracks.remove(get_object_or_404(MusicTrack, id=song_id))
    return redirect("playlist_page", playlist_id=playlist_id)

@login_required
@require_POST
def add_to_playlist(request, playlist_id, song_id):
    playlist = _get_own_playlist(request, playlist_id)
    playlist.tracks.add(get_object_or_404(MusicTrack, id=song_id))
    return redirect("playlist_page", playlist_id=playlist_id)

@login_required
@require_POST
def delete_playlist(request, playlist_id):
    _get_own_playlist(request, playlist_id).delete()
    return redirect("playlists_page")
