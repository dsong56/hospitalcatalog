from django.template.defaulttags import register
from ..models import UserProfile

@register.filter(attr=None)
def get_user_profile_attr(user, attr):
    user_profile = UserProfile.objects.get(user=user)
    return getattr(user_profile, attr)

@register.filter
def is_librarian(user):
    # maybe you could also do this in template but i have not been able to get it to work
    return user.groups.filter(name="Librarian").exists()

# from: https://stackoverflow.com/questions/68290318/django-adding-custom-class-to-label-tag
@register.simple_tag
def render_label(bound_field, css_class):
    return bound_field.label_tag(attrs={'class': css_class})