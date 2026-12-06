from django.contrib import admin

from .models import MusicTrack


@admin.register(MusicTrack)
class MusicTrackAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "genre", "uploaded_at")
    list_filter = ("genre",)
    search_fields = ("title", "artist__name")
