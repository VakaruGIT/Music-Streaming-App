from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TrackForm
from .models import MusicTrack


def _get_editable_track(request, track_id):
    track = get_object_or_404(MusicTrack, id=track_id)
    if not track.can_edit(request.user):
        raise PermissionDenied
    return track


@login_required
def track_list(request):
    tracks = MusicTrack.objects.select_related("artist")
    return render(request, "music/track_list.html", {"tracks": tracks})


@login_required
def track_search(request):
    title = request.GET.get("title", "").strip()
    artist = request.GET.get("artist", "").strip()
    genre = request.GET.get("genre", "").strip()

    tracks = None
    if title or artist or genre:
        tracks = MusicTrack.objects.select_related("artist")
        if title:
            tracks = tracks.filter(title__icontains=title)
        if artist:
            tracks = tracks.filter(artist__name__icontains=artist)
        if genre:
            tracks = tracks.filter(genre__icontains=genre)

    context = {"tracks": tracks, "query": {"title": title, "artist": artist, "genre": genre}}
    return render(request, "music/track_search.html", context)


@login_required
def track_upload(request):
    if not request.user.is_artist:
        raise PermissionDenied
    form = TrackForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        track = form.save(commit=False)
        track.artist = request.user
        track.save()
        messages.success(request, f"Uploaded “{track.title}”.")
        return redirect("music:track_list")
    return render(request, "music/track_form.html", {"form": form, "title": "Upload track"})


@login_required
def track_edit(request, track_id):
    track = _get_editable_track(request, track_id)
    form = TrackForm(request.POST or None, request.FILES or None, instance=track)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Track updated.")
        return redirect("music:track_list")
    return render(request, "music/track_form.html", {"form": form, "title": f"Edit “{track.title}”"})


@login_required
@require_POST
def track_delete(request, track_id):
    track = _get_editable_track(request, track_id)
    track.delete()
    messages.success(request, f"Deleted “{track.title}”.")
    return redirect("music:track_list")
