from django.db import models
from django.contrib.auth.models import Group, User


from django.db import models
from django.contrib.auth.models import User, Group

class MedicalEquipment(models.Model):
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        app_label = 'medicalequipment'  # ✅ Explicitly add app label if issues persist

    def __str__(self):
        return self.name

class UsageHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    equipment = models.ForeignKey(MedicalEquipment, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    def __str__(self):
        return f"{self.user.username} used {self.equipment.name} from {self.start_time} to {self.end_time}"

def assign_user_group(user):
    """Assigns a user to the 'Patron' group by default."""
    patron_group, created = Group.objects.get_or_create(name="Patron")
    if not user.groups.filter(name="Patron").exists():
        user.groups.add(patron_group)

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