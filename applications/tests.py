from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
import shutil
import tempfile

from accounts.models import UserProfile
from jobs.models import Job

from .models import JobApplication


class ApplicationTests(TestCase):
    def setUp(self):
        self.media_root = tempfile.mkdtemp()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_root)
        self.settings_override.enable()
        self.recruiter = User.objects.create_user('recruiter', 'recruiter@example.com', 'StrongPass123!')
        self.recruiter.profile.role = UserProfile.Role.RECRUITER
        self.recruiter.profile.save()
        self.applicant = User.objects.create_user('applicant', 'applicant@example.com', 'StrongPass123!')
        self.job = Job.objects.create(
            title='Django Developer',
            company='Acme',
            location='Mumbai',
            category='Technology',
            salary=1000000,
            description='Build web applications.',
            recruiter=self.recruiter,
        )

    def tearDown(self):
        self.settings_override.disable()
        shutil.rmtree(self.media_root)
        super().tearDown()

    def _resume(self, name='resume.pdf'):
        return SimpleUploadedFile(name, b'%PDF-1.4 test resume', content_type='application/pdf')

    def test_application_prevents_duplicates_and_sets_pending_status(self):
        self.client.force_login(self.applicant)
        apply_url = reverse('apply_to_job', args=[self.job.id])

        response = self.client.post(apply_url, {'resume': self._resume()})
        duplicate_response = self.client.post(apply_url, {'resume': self._resume()})

        self.assertRedirects(response, reverse('my_applications'))
        self.assertRedirects(duplicate_response, reverse('job_detail', args=[self.job.id]))
        application = JobApplication.objects.get(user=self.applicant, job=self.job)
        self.assertEqual(application.status, JobApplication.Status.PENDING)
        self.assertEqual(JobApplication.objects.count(), 1)

    def test_resume_extension_is_validated(self):
        self.client.force_login(self.applicant)

        response = self.client.post(reverse('apply_to_job', args=[self.job.id]), {'resume': self._resume('resume.txt')})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Upload a PDF, DOC, or DOCX resume.')
        self.assertFalse(JobApplication.objects.exists())

    def test_recruiter_can_update_status_but_applicant_cannot(self):
        application = JobApplication.objects.create(user=self.applicant, job=self.job, resume=self._resume())
        update_url = reverse('update_application_status', args=[application.id])
        self.client.force_login(self.applicant)

        denied_response = self.client.post(update_url, {'status': JobApplication.Status.ACCEPTED})
        application.refresh_from_db()
        self.assertRedirects(denied_response, reverse('job_detail', args=[self.job.id]))
        self.assertEqual(application.status, JobApplication.Status.PENDING)

        self.client.force_login(self.recruiter)
        accepted_response = self.client.post(update_url, {'status': JobApplication.Status.ACCEPTED})
        application.refresh_from_db()
        self.assertRedirects(accepted_response, reverse('job_applicants', args=[self.job.id]))
        self.assertEqual(application.status, JobApplication.Status.ACCEPTED)
