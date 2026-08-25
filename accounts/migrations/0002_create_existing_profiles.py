from django.db import migrations


def create_profiles_for_existing_users(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    UserProfile = apps.get_model('accounts', 'UserProfile')
    Job = apps.get_model('jobs', 'Job')

    existing_profile_ids = set(UserProfile.objects.values_list('user_id', flat=True))
    recruiter_ids = set(Job.objects.values_list('recruiter_id', flat=True).distinct())
    profiles = [
        UserProfile(user_id=user_id, role='recruiter' if user_id in recruiter_ids else 'job_seeker')
        for user_id in User.objects.exclude(id__in=existing_profile_ids).values_list('id', flat=True)
    ]
    UserProfile.objects.bulk_create(profiles)
    UserProfile.objects.filter(user_id__in=recruiter_ids).update(role='recruiter')


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
        ('jobs', '0002_alter_job_options'),
    ]

    operations = [
        migrations.RunPython(create_profiles_for_existing_users, migrations.RunPython.noop),
    ]
