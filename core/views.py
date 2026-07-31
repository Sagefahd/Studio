from django.shortcuts import render

from announcements.models import Announcement
from catalog.models import Package, ServiceCategory


def home(request):
    categories = ServiceCategory.objects.filter(is_active=True)
    featured_packages = Package.objects.filter(is_active=True, is_featured=True).select_related('category')[:6]
    announcements = Announcement.objects.filter(is_published=True)[:3]
    return render(request, 'core/home.html', {
        'categories': categories,
        'featured_packages': featured_packages,
        'announcements': announcements,
    })


def about(request):
    return render(request, 'core/about.html')
