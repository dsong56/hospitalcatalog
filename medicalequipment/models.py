from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('patron', 'Patron'),
        ('librarian', 'Librarian'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='patron')
    profile_picture = models.URLField(blank=True, null=True)
    join_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    interests = models.TextField(blank=True, null=True)
    birthday = models.DateField(blank=True, null=True)