from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'payment_type', 'provider', 'network', 'amount', 'phone_number', 'status', 'created_at']
    list_filter = ['provider', 'payment_type', 'status', 'created_at']
    search_fields = ['order__id', 'phone_number', 'reference_id', 'external_id']
    readonly_fields = ['reference_id', 'created_at', 'updated_at', 'raw_callback']
