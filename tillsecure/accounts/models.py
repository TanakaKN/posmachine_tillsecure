from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_PLATFORM_OWNER = 'PLATFORM_OWNER'
    ROLE_SHOP_OWNER = 'SHOP_OWNER'
    ROLE_TELLER = 'TELLER'
    ROLE_SECURITY = 'SECURITY'

    ROLE_CHOICES = [
        (ROLE_PLATFORM_OWNER, 'Platform Owner'),
        (ROLE_SHOP_OWNER, 'Shop Owner'),
        (ROLE_TELLER, 'Teller'),
        (ROLE_SECURITY, 'Security'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    # 🔐 NEW
    must_change_password = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
