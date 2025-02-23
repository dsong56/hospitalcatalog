from django.db import models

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