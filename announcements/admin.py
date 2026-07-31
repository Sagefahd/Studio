from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_date', 'is_published', 'created_at']
    list_filter = ['is_published']
    list_editable = ['is_published']
    search_fields = ['title', 'body']
