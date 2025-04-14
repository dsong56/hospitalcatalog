from django.template.defaulttags import register
from ..models import UserProfile

@register.filter(attr=None)
def get_user_profile_attr(user, attr):
    user_profile = UserProfile.objects.get(user=user)
    return getattr(user_profile, attr)