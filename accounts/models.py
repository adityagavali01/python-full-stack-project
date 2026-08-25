from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    class Role(models.TextChoices):
        JOB_SEEKER = 'job_seeker', 'Job seeker'
        RECRUITER = 'recruiter', 'Recruiter'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.JOB_SEEKER)

    @property
    def is_recruiter(self):
        return self.role == self.Role.RECRUITER

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'
