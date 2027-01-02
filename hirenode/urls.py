"""
URL configuration for hirenode project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from rest_framework.authtoken.views import ObtainAuthToken

from accounts.views import  EmployerSignUpView,EmployerProfileUpdateView,JobSeekerSignUpView,JobSeekerProfileUpdateView,SkillCreateView,SkillListView

from job_management.views import JobCreateListView,JobRetrieveUpdateDeleteView

from apply_job_management.views import JobApplicationCreateView,JobApplicationListView,JobApplicationRetrieveDeleteView,JobListView,JobRetrieveView

from job_application_management.views import  JobApplicantsListView, JobApplicationRetrieveView,ApplicationStatusUpdateView,InterviewListCreateView,InterviewRetrieveUpdateDeleteView,CandidateAIEvaluationView,CandidateAIEvaluationRetrieveView


urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('token/', ObtainAuthToken.as_view()),

    # Accounts
    path('employee/signup/', EmployerSignUpView.as_view()),
    path('employees/<int:pk>/', EmployerProfileUpdateView.as_view()),

    path('jobseeker/signup/', JobSeekerSignUpView.as_view()),
    path('jobseeker/<int:pk>/', JobSeekerProfileUpdateView.as_view()),

    path('skills/', SkillListView.as_view()),
    path('skills/create/', SkillCreateView.as_view()),

    # Employer - Job Management
    path('employer/jobs/', JobCreateListView.as_view()),
    path('employer/jobs/<int:pk>/', JobRetrieveUpdateDeleteView.as_view()),

    # Job Seeker - Job Discovery
    path('jobs/', JobListView.as_view()),
    path('jobs/<int:pk>/', JobRetrieveView.as_view()),

    # Job Seeker - Applications
    path('job/<int:pk>/apply/', JobApplicationCreateView.as_view()),
    path('my-applications/', JobApplicationListView.as_view()),
    path('my-applications/<int:pk>/', JobApplicationRetrieveDeleteView.as_view()),

    # Employer - Applicant Management
    path('employer/jobs/<int:pk>/applicants/', JobApplicantsListView.as_view()),

    path('employer/applications/<int:pk>/',JobApplicationRetrieveView.as_view()),
    path('employer/applications/<int:pk>/status/',ApplicationStatusUpdateView.as_view()),

    # Employer - Interviews
    path('employer/applications/<int:pk>/interviews/',InterviewListCreateView.as_view()),
    path('employer/interviews/<int:pk>/',InterviewRetrieveUpdateDeleteView.as_view()),

    # Employer - AI Evaluation
    path('employer/applications/<int:pk>/ai-evaluation/',CandidateAIEvaluationView.as_view()),
    path('employer/applications/<int:pk>/ai-evaluation/result/',CandidateAIEvaluationRetrieveView.as_view()),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
