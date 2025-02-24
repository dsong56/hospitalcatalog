from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group
from django.conf import settings
from allauth.account.signals import user_signed_up

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def assign_patron_group_on_user_creation(sender, instance, created, **kwargs):
    """Assign new users to the 'Patron' group upon creation."""
    if created:
        patron_group, _ = Group.objects.get_or_create(name='Patron')
        if not instance.groups.filter(name='Patron').exists():
            instance.groups.add(patron_group)
            print(f"User {instance.username} assigned to 'Patron' group (Standard Signup)")

@receiver(user_signed_up)
def assign_patron_group_on_oauth_signup(request, user, **kwargs):
    """Assign new users signing up via OAuth to the 'Patron' group."""
    patron_group, _ = Group.objects.get_or_create(name='Patron')
    if not user.groups.filter(name='Patron').exists():
        user.groups.add(patron_group)
        print(f"OAuth user {user.username} assigned to 'Patron' group")
