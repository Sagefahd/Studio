from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('order/<int:order_id>/deposit/', views.pay_deposit, name='pay_deposit'),
    path('order/<int:order_id>/balance/', views.pay_balance, name='pay_balance'),
    path('confirm/<int:payment_id>/', views.confirm_payment, name='confirm'),
    path('callback/nalo/', views.nalo_payment_callback, name='nalo_callback'),
]
