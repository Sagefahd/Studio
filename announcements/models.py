from django.db import models
from django.urls import reverse
from django.utils import timezone


class Announcement(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    image = models.ImageField(upload_to='announcements/', blank=True, null=True)
    event_date = models.DateTimeField(null=True, blank=True, help_text="If this is about an upcoming event")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('announcements:detail', args=[self.pk])

    @property
    def is_upcoming(self):
        return bool(self.event_date and self.event_date > timezone.now())
