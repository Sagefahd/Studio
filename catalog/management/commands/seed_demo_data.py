from django.core.management.base import BaseCommand

from accounts.models import User
from announcements.models import Announcement
from catalog.models import Package, PackageFeature, ServiceCategory


class Command(BaseCommand):
    help = "Seeds demo service categories, packages, and an announcement."

    def handle(self, *args, **options):
        if not User.objects.filter(is_owner=True).exists():
            User.objects.create_superuser(phone_number='0200000000', password='admin1234')
            self.stdout.write(self.style.SUCCESS('Created owner login -> phone: 0200000000 / password: admin1234'))

        data = {
            'Photoshoot': {
                'icon': 'bi-camera', 'packages': [
                    ('Portrait Session', 450, ['5 edited pictures', '4 retouched photos', '1 hour studio session', '2 outfit changes']),
                    ('Wedding Package', 3500, ['Full day coverage', '200 edited pictures', '1 wedding album', '2 photographers']),
                ]
            },
            'Graphic Design': {
                'icon': 'bi-palette', 'packages': [
                    ('Logo & Brand Kit', 800, ['3 logo concepts', 'Business card design', 'Brand color palette', '2 revisions']),
                ]
            },
            'Video Editing': {
                'icon': 'bi-film', 'packages': [
                    ('Highlight Reel', 600, ['Up to 5 min edited video', 'Color grading', 'Background music licensing']),
                ]
            },
            'Drone Shoot': {
                'icon': 'bi-airplane', 'packages': [
                    ('Aerial Coverage', 900, ['30 min flight time', '20 edited aerial photos', '2 min aerial video']),
                ]
            },
            '360 Shoot': {
                'icon': 'bi-arrow-repeat', 'packages': [
                    ('Property 360 Tour', 1200, ['Up to 10 rooms', 'Interactive virtual tour link', '360 photo gallery']),
                ]
            },
        }

        for cat_name, cat_data in data.items():
            category, _ = ServiceCategory.objects.get_or_create(name=cat_name, defaults={'icon': cat_data['icon']})
            for name, price, features in cat_data['packages']:
                package, created = Package.objects.get_or_create(
                    category=category, name=name, defaults={'price': price, 'is_featured': True}
                )
                if created:
                    for i, text in enumerate(features):
                        PackageFeature.objects.create(package=package, text=text, order=i)

        Announcement.objects.get_or_create(
            title='Studio now offering 360° virtual tours!',
            defaults={'body': 'We have expanded our services to include immersive 360° virtual tours for real estate and events. Book a slot today!'}
        )

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
