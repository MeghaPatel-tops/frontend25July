from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile_if_missing(sender, instance, created, **kwargs):
    """Automatically create a UserProfile for newly created Users if missing.

    Skips creation when explicitly suppressed (e.g. RegisterSerializer sets
    _skip_auto_profile=True before saving so it creates the profile once with
    all validated fields and the requested role/status).
    """
    if not created:
        return
    if getattr(instance, '_skip_auto_profile', False):
        return
    if UserProfile.objects.filter(user=instance).exists():
        return

    role = UserProfile.ROLE_ADMIN if instance.is_superuser else UserProfile.ROLE_CUSTOMER
    UserProfile.objects.get_or_create(
        user=instance,
        defaults={
            'role': role,
            'contact': '',
            'home_address': '',
            'area': '',
            'pincode': '',
            'status': UserProfile.STATUS_ACTIVE,
        },
    )
