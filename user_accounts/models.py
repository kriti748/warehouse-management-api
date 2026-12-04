from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('AUDITOR', 'Auditor'),
        ('TECHNICIAN', 'Technician'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='TECHNICIAN'
    )

    def __str__(self):
        return f"{self.username} - {self.role}"
    AUTH_USER_MODEL = 'user_accounts.User'