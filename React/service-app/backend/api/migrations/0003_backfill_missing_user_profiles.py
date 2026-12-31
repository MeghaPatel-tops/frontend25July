from django.conf import settings
from django.db import migrations


def backfill_missing_user_profiles(apps, schema_editor):
    app_label, model_name = settings.AUTH_USER_MODEL.split('.')
    User = apps.get_model(app_label, model_name)
    UserProfile = apps.get_model('api', 'UserProfile')

    existing_profile_user_ids = set(
        UserProfile.objects.values_list('user_id', flat=True)
    )

    for user in User.objects.all():
        if user.id in existing_profile_user_ids:
            continue
        role = 'admin' if user.is_superuser else 'customer'
        UserProfile.objects.create(
            user_id=user.id,
            role=role,
            contact='',
            home_address='',
            area='',
            pincode='',
            status='active' if user.is_active else 'inactive',
        )


def noop_reverse(apps, schema_editor):
    # Intentionally a no-op to preserve existing profile data on rollback.
    pass


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('api', '0002_booking_payment_providerprofile_service_and_more'),
    ]

    operations = [
        migrations.RunPython(backfill_missing_user_profiles, noop_reverse),
    ]
