from django import forms

from .models import Order

INPUT = "w-full border border-forest/20 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-gold"


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['contact_phone', 'location', 'preferred_date', 'notes']
        widgets = {
            'contact_phone': forms.TextInput(attrs={'class': INPUT, 'placeholder': '0244123456'}),
            'location': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Shoot / delivery location'}),
            'preferred_date': forms.DateInput(attrs={'class': INPUT, 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': INPUT, 'rows': 3, 'placeholder': 'Anything else we should know?'}),
        }
