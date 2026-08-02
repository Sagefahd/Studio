import re

from django import forms

from .models import User

INPUT = "w-full border border-forest/20 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-gold"


def clean_gh_phone(value):
    digits = re.sub(r'\D', '', value or '')
    if digits.startswith('233'):
        digits = '0' + digits[3:]
    if len(digits) != 10 or not digits.startswith('0'):
        raise forms.ValidationError('Enter a valid Ghanaian phone number, e.g. 0244123456')
    return digits


class PhoneForm(forms.Form):
    phone_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': '0244123456', 'class': INPUT, 'inputmode': 'tel'})
    )

    def clean_phone_number(self):
        return clean_gh_phone(self.cleaned_data['phone_number'])


class OTPVerifyForm(forms.Form):
    code = forms.CharField(
        max_length=8,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter OTP', 'class': INPUT + ' text-center tracking-[0.5em] text-lg',
            'inputmode': 'numeric', 'autocomplete': 'one-time-code'
        })
    )


class ProfileCompletionForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['full_name', 'email', 'location', 'alternate_phone']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Full name'}),
            'email': forms.EmailInput(attrs={'class': INPUT, 'placeholder': 'Email (optional)'}),
            'location': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'e.g. East Legon, Accra'}),
            'alternate_phone': forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Alternate number (optional)'}),
        }
