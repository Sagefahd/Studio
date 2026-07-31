from django import forms

from announcements.models import Announcement
from catalog.models import Package, PackageFeature, ServiceCategory
from orders.models import Order


class ServiceCategoryForm(forms.ModelForm):
    class Meta:
        model = ServiceCategory
        fields = ['name', 'description', 'icon', 'image', 'is_active', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'bi-camera'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class PackageForm(forms.ModelForm):
    class Meta:
        model = Package
        fields = ['category', 'name', 'short_description', 'description', 'price', 'duration', 'image', 'is_active', 'is_featured']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'short_description': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Half day'}),
        }


PackageFeatureFormSet = forms.inlineformset_factory(
    Package, PackageFeature, fields=['text', 'order'], extra=3, can_delete=True,
    widgets={
        'text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5 edited pictures'}),
        'order': forms.NumberInput(attrs={'class': 'form-control', 'style': 'width:80px'}),
    }
)


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'body', 'image', 'event_date', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'event_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        widgets = {'status': forms.Select(attrs={'class': 'form-select'})}
