import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Phone number is required')
        user = self.model(phone_number=phone_number, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_owner', True)
        extra_fields.setdefault('phone_verified', True)
        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractUser):
    """Custom user authenticated by phone number + OTP instead of username/password."""
    username = None
    phone_number = models.CharField(max_length=15, unique=True, help_text="e.g. 0244123456")
    full_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, help_text="e.g. East Legon, Accra")
    alternate_phone = models.CharField(max_length=15, blank=True)
    phone_verified = models.BooleanField(default=False)
    is_owner = models.BooleanField(default=False, help_text="Business owner / super-admin of the dashboard")
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.full_name or self.phone_number

    @property
    def display_name(self):
        return self.full_name or self.phone_number


class OTP(models.Model):
    class Purpose(models.TextChoices):
        SIGNUP = 'signup', 'Signup / Login'
        RESET = 'reset', 'Password reset'

    phone_number = models.CharField(max_length=15, db_index=True)
    code = models.CharField(max_length=8)
    purpose = models.CharField(max_length=10, choices=Purpose.choices, default=Purpose.SIGNUP)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    attempts = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"OTP for {self.phone_number}"

    @staticmethod
    def generate_code():
        length = settings.OTP_LENGTH
        return ''.join(random.choices('0123456789', k=length))

    @property
    def is_expired(self):
        expiry = self.created_at + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
        return timezone.now() > expiry

    def is_valid(self, code):
        return (not self.is_used) and (not self.is_expired) and (self.code == code) and (self.attempts < 5)
