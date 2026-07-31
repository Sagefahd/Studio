from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.request_otp, name='login'),
    path('login/verify/', views.verify_otp, name='verify_otp'),
    path('login/resend/', views.resend_otp, name='resend_otp'),
    path('profile/complete/', views.complete_profile, name='complete_profile'),
    path('logout/', views.user_logout, name='logout'),
]
