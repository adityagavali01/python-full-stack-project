from django.urls import path

from . import views


urlpatterns = [
    path('apply/<int:job_id>/', views.apply_to_job, name='apply_to_job'),
    path('mine/', views.my_applications, name='my_applications'),
    path('job/<int:job_id>/', views.job_applicants, name='job_applicants'),
    path('<int:application_id>/status/', views.update_application_status, name='update_application_status'),
    path('<int:application_id>/resume/', views.download_resume, name='download_resume'),
]
