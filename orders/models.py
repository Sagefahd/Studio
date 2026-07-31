from decimal import Decimal

from django.conf import settings
from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = 'pending_payment', 'Pending deposit payment'
        DEPOSIT_PAID = 'deposit_paid', 'Deposit paid - booked'
        IN_PROGRESS = 'in_progress', 'Shoot/Service in progress'
        AWAITING_BALANCE = 'awaiting_balance', 'Awaiting balance payment'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT)

    contact_phone = models.CharField(max_length=15)
    location = models.CharField(max_length=255, help_text="Where the shoot/service will take place")
    preferred_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Any special instructions for the team")

    deposit_percentage = models.PositiveSmallIntegerField(default=50)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.pk} - {self.user}"

    @property
    def total_amount(self) -> Decimal:
        return sum((item.subtotal for item in self.items.all()), Decimal('0.00'))

    @property
    def deposit_amount(self) -> Decimal:
        amount = (self.total_amount * self.deposit_percentage / 100)
        return amount.quantize(Decimal('0.01'))

    @property
    def balance_amount(self) -> Decimal:
        return (self.total_amount - self.deposit_amount).quantize(Decimal('0.01'))

    @property
    def deposit_paid(self) -> bool:
        return self.payments.filter(payment_type='deposit', status='successful').exists()

    @property
    def balance_paid(self) -> bool:
        return self.payments.filter(payment_type='balance', status='successful').exists()

    @property
    def fully_paid(self) -> bool:
        return self.deposit_paid and self.balance_paid


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    package = models.ForeignKey('catalog.Package', on_delete=models.PROTECT, related_name='order_items')
    package_name = models.CharField(max_length=150)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveSmallIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.package_name}"

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity

    def save(self, *args, **kwargs):
        if not self.package_name:
            self.package_name = self.package.name
        if not self.unit_price:
            self.unit_price = self.package.price
        super().save(*args, **kwargs)
