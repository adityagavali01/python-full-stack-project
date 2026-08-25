from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


from .models import UserProfile


class AuthenticationTests(TestCase):
    def test_registration_creates_recruiter_profile(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'recruiter',
                'email': 'recruiter@example.com',
                'password': 'StrongPass123!',
                'confirm_password': 'StrongPass123!',
                'role': UserProfile.Role.RECRUITER,
            },
        )

        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='recruiter')
        self.assertTrue(user.check_password('StrongPass123!'))
        self.assertEqual(user.profile.role, UserProfile.Role.RECRUITER)

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user('existing', 'existing@example.com', 'StrongPass123!')

        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'email': 'existing@example.com',
                'password': 'StrongPass123!',
                'confirm_password': 'StrongPass123!',
                'role': UserProfile.Role.JOB_SEEKER,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')
        self.assertEqual(User.objects.count(), 1)

    def test_login_honors_safe_next_url(self):
        user = User.objects.create_user('member', 'member@example.com', 'StrongPass123!')

        response = self.client.post(
            reverse('login'),
            {'username': user.username, 'password': 'StrongPass123!', 'next': reverse('job_list')},
        )

        self.assertRedirects(response, reverse('job_list'), fetch_redirect_response=False)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")
