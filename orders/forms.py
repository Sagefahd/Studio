from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['contact_phone', 'location', 'preferred_date', 'notes']
        widgets = {
            'contact_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '0244123456'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Shoot / delivery location'}),
            'preferred_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Anything else we should know?'}),
        }
