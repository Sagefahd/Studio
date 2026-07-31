import uuid

from django.db import models


class Payment(models.Model):
    class PaymentType(models.TextChoices):
        DEPOSIT = 'deposit', 'Deposit (booking)'
        BALANCE = 'balance', 'Balance (final settlement)'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SUCCESSFUL = 'successful', 'Successful'
        FAILED = 'failed', 'Failed'

    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='payments')
    payment_type = models.CharField(max_length=10, choices=PaymentType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    phone_number = models.CharField(max_length=15, help_text="MoMo number the payment is requested from")

    reference_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, help_text="MTN MoMo X-Reference-Id")
    external_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    provider_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_payment_type_display()} - GHS {self.amount} - {self.status}"
