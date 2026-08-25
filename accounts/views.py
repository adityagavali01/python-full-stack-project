from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .models import UserProfile


def home(request):
    from jobs.models import Job

    latest_jobs = Job.objects.select_related('recruiter').order_by('-created_at')[:3]
    return render(request, 'home.html', {'latest_jobs': latest_jobs})


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('login')

    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    next_url = request.POST.get('next') or request.GET.get('next')
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return HttpResponseRedirect(next_url)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html', {'next': next_url})


@login_required
def dashboard(request):
    from applications.models import JobApplication
    from jobs.models import Job

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    applications = JobApplication.objects.filter(user=request.user).select_related('job').order_by('-applied_at')
    posted_jobs = Job.objects.filter(recruiter=request.user).order_by('-created_at') if profile.is_recruiter else Job.objects.none()
    return render(
        request,
        'dashboard.html',
        {
            'profile': profile,
            'applications': applications,
            'posted_jobs': posted_jobs,
            'posted_jobs_count': posted_jobs.count(),
        },
    )


@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')
