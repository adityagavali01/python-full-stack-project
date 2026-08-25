from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.core.exceptions import PermissionDenied
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import UserProfile
from jobs.models import Job
from .forms import ApplicationForm, ApplicationStatusForm
from .models import JobApplication


@login_required
def apply_to_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.is_recruiter:
        messages.error(request, 'Recruiter accounts cannot apply for jobs.')
        return redirect('job_detail', id=job.id)
    if request.user == job.recruiter:
        messages.error(request, 'You cannot apply to your own job posting.')
        return redirect('job_detail', id=job.id)
    if JobApplication.objects.filter(user=request.user, job=job).exists():
        messages.info(request, 'You have already applied for this job.')
        return redirect('job_detail', id=job.id)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.job = job
            try:
                with transaction.atomic():
                    application.save()
            except IntegrityError:
                messages.info(request, 'You have already applied for this job.')
            else:
                messages.success(request, 'Your application has been submitted.')
                return redirect('my_applications')
    else:
        form = ApplicationForm()

    return render(request, 'apply_job.html', {'form': form, 'job': job})


@login_required
def my_applications(request):
    applications = JobApplication.objects.filter(user=request.user).select_related('job').order_by('-applied_at')
    return render(request, 'my_applications.html', {'applications': applications})


@login_required
def job_applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.user != job.recruiter:
        messages.error(request, 'Only the recruiter who posted this job can view its applicants.')
        return redirect('job_detail', id=job.id)

    applications = JobApplication.objects.filter(job=job).select_related('user')
    return render(
        request,
        'job_applicants.html',
        {'job': job, 'applications': applications, 'status_form': ApplicationStatusForm()},
    )


@login_required
@require_POST
def update_application_status(request, application_id):
    application = get_object_or_404(JobApplication.objects.select_related('job'), id=application_id)
    if request.user != application.job.recruiter:
        messages.error(request, 'Only the recruiter who posted this job can update applications.')
        return redirect('job_detail', id=application.job.id)

    form = ApplicationStatusForm(request.POST, instance=application)
    if form.is_valid():
        form.save()
        messages.success(request, 'Application status updated.')
    else:
        messages.error(request, 'Please select a valid application status.')
    return redirect('job_applicants', job_id=application.job.id)


@login_required
def download_resume(request, application_id):
    application = get_object_or_404(JobApplication.objects.select_related('job'), id=application_id)
    if request.user != application.user and request.user != application.job.recruiter:
        raise PermissionDenied('You do not have permission to access this resume.')
    return FileResponse(application.resume.open('rb'), as_attachment=True, filename=application.resume.name.rsplit('/', 1)[-1])
