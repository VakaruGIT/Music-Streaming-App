from django.urls import path

from . import views

app_name = "playlists"

urlpatterns = [
    path("", views.playlist_list, name="playlist_list"),
    path("new/", views.playlist_create, name="playlist_create"),
    path("<int:playlist_id>/", views.playlist_detail, name="playlist_detail"),
    path("<int:playlist_id>/edit/", views.playlist_edit, name="playlist_edit"),
    path("<int:playlist_id>/delete/", views.playlist_delete, name="playlist_delete"),
    path("<int:playlist_id>/tracks/<int:track_id>/add/", views.playlist_add_track, name="playlist_add_track"),
    path("<int:playlist_id>/tracks/<int:track_id>/remove/", views.playlist_remove_track, name="playlist_remove_track"),
]
