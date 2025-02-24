from django.db import models
from django.contrib.auth.models import Group, User

class Department(models.Model):
    name = models.CharField(max_length=200, unique=True)
    def __str__(self):
        return self.name

class Equipment(models.Model):
    name = models.CharField(max_length=200)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    location = models.CharField(max_length=200)
    is_checked_out = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.name} ({self.department.name}) - {self.location}"
# Create your models here.

def assign_user_group(user):
    """Assigns a user to the 'Patron' group by default."""
    patron_group, created = Group.objects.get_or_create(name="Patron")
    if not user.groups.filter(name="Patron").exists():
        user.groups.add(patron_group)
