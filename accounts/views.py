from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import OTPVerifyForm, PhoneForm, ProfileCompletionForm
from .models import OTP, User
from .sms import send_otp_sms


def request_otp(request):
    if request.method == 'POST':
        form = PhoneForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            otp = OTP.objects.create(phone_number=phone_number, code=OTP.generate_code())
            send_otp_sms(phone_number, otp.code)
            request.session['otp_phone'] = phone_number
            messages.success(request, 'We sent a verification code to your phone.')
            return redirect('accounts:verify_otp')
    else:
        form = PhoneForm()
    return render(request, 'accounts/request_otp.html', {'form': form})


def verify_otp(request):
    phone_number = request.session.get('otp_phone')
    if not phone_number:
        return redirect('accounts:request_otp')

    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            otp = OTP.objects.filter(phone_number=phone_number, is_used=False).order_by('-created_at').first()
            if otp is None:
                messages.error(request, 'No pending code found. Please request a new one.')
                return redirect('accounts:request_otp')

            otp.attempts += 1
            otp.save(update_fields=['attempts'])

            if otp.is_valid(code):
                otp.is_used = True
                otp.save(update_fields=['is_used'])

                user, created = User.objects.get_or_create(
                    phone_number=phone_number,
                    defaults={'phone_verified': True},
                )
                if not user.phone_verified:
                    user.phone_verified = True
                    user.save(update_fields=['phone_verified'])

                login(request, user)
                del request.session['otp_phone']

                if created or not user.full_name or not user.location:
                    return redirect('accounts:complete_profile')
                return redirect(request.GET.get('next') or 'core:home')
            else:
                if otp.is_expired:
                    messages.error(request, 'That code has expired. Please request a new one.')
                else:
                    messages.error(request, 'Incorrect code. Please try again.')
    else:
        form = OTPVerifyForm()
    return render(request, 'accounts/verify_otp.html', {'form': form, 'phone_number': phone_number})


def resend_otp(request):
    phone_number = request.session.get('otp_phone')
    if phone_number:
        otp = OTP.objects.create(phone_number=phone_number, code=OTP.generate_code())
        send_otp_sms(phone_number, otp.code)
        messages.success(request, 'A new code has been sent.')
    return redirect('accounts:verify_otp')


@login_required
def complete_profile(request):
    if request.method == 'POST':
        form = ProfileCompletionForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile saved. You can now place an order!')
            return redirect('core:home')
    else:
        form = ProfileCompletionForm(instance=request.user)
    return render(request, 'accounts/complete_profile.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('core:home')
