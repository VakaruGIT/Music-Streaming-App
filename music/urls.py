from django.urls import path

from . import views

app_name = "music"

urlpatterns = [
    path("", views.track_list, name="track_list"),
    path("search/", views.track_search, name="track_search"),
    path("tracks/upload/", views.track_upload, name="track_upload"),
    path("tracks/<int:track_id>/edit/", views.track_edit, name="track_edit"),
    path("tracks/<int:track_id>/delete/", views.track_delete, name="track_delete"),
]
