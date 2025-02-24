from django.db import models
from django.contrib.auth.models import Group, User

# Create your models here.

def assign_user_group(user):
    """Assigns a user to the 'Patron' group by default."""
    patron_group, created = Group.objects.get_or_create(name="Patron")
    if not user.groups.filter(name="Patron").exists():
        user.groups.add(patron_group)
