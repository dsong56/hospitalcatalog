from django.db import models
from django.contrib.auth.models import Group, User
from django import forms

from django.db import models
from django.contrib.auth.models import User, Group
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from storages.backends.s3boto3 import S3Boto3Storage
from django.conf import settings
from django import forms



from medicalequipment.settings import AWS_S3_CUSTOM_DOMAIN

import logging
logger = logging.getLogger(__name__)

class Location(models.Model):
    name = models.CharField(max_length=200)
    longitude = models.FloatField(default=0.0)
    latitude = models.FloatField(default=0.0)
    floor = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.name} at {self.latitude}, {self.longitude}"

class Type(models.Model):
    name = models.CharField(max_length=200)
    description = models.CharField(max_length=400)


    def __str__(self):
        return self.name

class Department(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name

class Equipment(models.Model):
    type = models.ForeignKey(Type, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    dropoff_location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="dropoff_location")
    is_checked_out = models.BooleanField(default=False)
    clean_status = models.BooleanField(default = True)
    image = models.URLField(max_length=200,
                             default="https://medicalequipment.s3.us-east-1.amazonaws.com/default-item.png")

    def __str__(self):
        return f"{self.type.name} ({self.department.name}) - {self.location} - {self.clean_status}"

class CleanStatus(models.Model):
     name = models.CharField(max_length=200, unique=True)
 
     def __str__(self):
         return self.name

class EquipmentUsageRequest(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    librarian = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_requests')
    request_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        equipment_name = self.equipment.type.name if self.equipment.type else "Unknown"
        return f"Request by {self.user.username} for {equipment_name} from {self.start_time} to {self.end_time} - Status: {self.get_status_display()}"



class UsageHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=10,
        choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
        default='pending'
    )

    def __str__(self):
        return f"{self.user.username} requested {self.equipment.type.name} from {self.start_time} to {self.end_time}, status: {self.status}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.URLField(default=f"https://{settings.AWS_S3_CUSTOM_DOMAIN}/default.jpg", max_length=200)
    role = models.CharField(max_length=20, choices=[('patron', 'Patron'), ('librarian', 'Librarian')], default='patron')

    def __str__(self):
        return self.user.username


class Upload(models.Model):
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField()

class PublicMediaStorage(S3Boto3Storage):
    location = 'media'
    default_acl = 'public-read'
    file_overwrite = False

def assign_user_group(user):
    """Assigns a user to the 'Patron' group by default."""
    patron_group, created = Group.objects.get_or_create(name="Patron")
    if not user.groups.filter(name="Patron").exists():
        user.groups.add(patron_group)

class Collection(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=True) 
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections')
    shared_users = models.ManyToManyField(User)
    requesting_users = models.ManyToManyField(User, related_name='requesting_user')
    items = models.ManyToManyField(Equipment)

    def save(self, *args, **kwargs):
        logger.warning(self.creator.userprofile.role)
        if hasattr(self.creator, 'userprofile') and self.creator.userprofile.role == 'patron':
            self.is_public = True
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class ItemReview(models.Model):
    equipment = models.ForeignKey('Equipment', on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])  # 1 to 5 stars
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.equipment} - {self.rating}⭐ by {self.user.username}"