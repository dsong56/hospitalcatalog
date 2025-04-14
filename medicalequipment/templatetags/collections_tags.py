from django.template.defaulttags import register
from django.contrib.auth.models import User
from ..models import Collection, UserProfile
from ..views import can_user_access_collection, can_user_edit_collection

import logging
logger = logging.getLogger(__name__)

@register.filter(collection=None)
def can_edit(user, collection):
    return can_user_edit_collection(collection, user)

@register.filter(collection=None)
def can_access(user, collection):
    return can_user_access_collection(collection, user)

@register.filter(collection=None)
def is_requesting(user, collection):
    return collection.requesting_users.filter(id=user.id).exists()

