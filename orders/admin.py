from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['package_name', 'unit_price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'total_amount', 'deposit_amount', 'deposit_paid', 'balance_paid', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__phone_number', 'user__full_name', 'contact_phone', 'location']
    inlines = [OrderItemInline]
    readonly_fields = ['created_at', 'updated_at']
