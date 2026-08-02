from django import forms

from announcements.models import Announcement
from catalog.models import Package, PackageFeature, ServiceCategory
from orders.models import Order

INPUT = "w-full border border-forest/20 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-gold"


class ServiceCategoryForm(forms.ModelForm):
    class Meta:
        model = ServiceCategory
        fields = ['name', 'description', 'icon', 'image', 'is_active', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT}),
            'description': forms.Textarea(attrs={'class': INPUT, 'rows': 2}),
            'icon': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'bi-camera'}),
            'order': forms.NumberInput(attrs={'class': INPUT}),
            'is_active': forms.CheckboxInput(attrs={'class': 'accent-gold h-4 w-4'}),
        }


class PackageForm(forms.ModelForm):
    class Meta:
        model = Package
        fields = ['category', 'name', 'short_description', 'description', 'price', 'duration', 'image', 'is_active', 'is_featured']
        widgets = {
            'category': forms.Select(attrs={'class': INPUT}),
            'name': forms.TextInput(attrs={'class': INPUT}),
            'short_description': forms.TextInput(attrs={'class': INPUT}),
            'description': forms.Textarea(attrs={'class': INPUT, 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': INPUT}),
            'duration': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'e.g. Half day'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'accent-gold h-4 w-4'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'accent-gold h-4 w-4'}),
        }


PackageFeatureFormSet = forms.inlineformset_factory(
    Package, PackageFeature, fields=['text', 'order'], extra=3, can_delete=True,
    widgets={
        'text': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'e.g. 5 edited pictures'}),
        'order': forms.NumberInput(attrs={'class': INPUT, 'style': 'width:80px'}),
    }
)


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'body', 'image', 'event_date', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT}),
            'body': forms.Textarea(attrs={'class': INPUT, 'rows': 4}),
            'event_date': forms.DateTimeInput(attrs={'class': INPUT, 'type': 'datetime-local'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'accent-gold h-4 w-4'}),
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        widgets = {'status': forms.Select(attrs={'class': INPUT})}
