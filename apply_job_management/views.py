from django.core.mail import send_mail
from django.shortcuts import get_object_or_404  

from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveDestroyAPIView,RetrieveAPIView
from rest_framework import authentication
from rest_framework.exceptions import PermissionDenied

from apply_job_management.models import JobApplication
from apply_job_management.serializers import JobApplicationSerializer

from accounts.permissions import IsJobSeeker

from job_management.models import Job
from job_management.serializers import JobSerializer

from job_application_management.models import ApplicationStatusHistory



class JobApplicationCreateView(CreateAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def perform_create(self, serializer):

        job_obj = get_object_or_404(
            Job,
            id=self.kwargs['pk'],
            status='published'
        )

        job_seeker_profile = self.request.user.job_seeker_profile

        job_application=serializer.save(
            job=job_obj,
            job_seeker=job_seeker_profile
        )

        ApplicationStatusHistory.objects.create(
            job_application=job_application,
            status=job_application.status
        )

        # Send application confirmation email
        send_mail(
            subject="HIRENODE - APPLICATION SUBMITTED",
            message=(
                f"Hello {self.request.user.username},\n\n"
                f"Your application for the position "
                f"'{job_obj.title}' at '{job_obj.company_name}' "
                f"has been successfully submitted.\n\n"
                f"Application Status: {job_application.status}\n\n"
                "Thank you for using Hirenode.\n\n"
                "Regards,\n"
                "Hirenode Team"
            ),
            from_email=None,
            recipient_list=[self.request.user.email],
            fail_silently=False
        )



class JobApplicationListView(ListAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def get_queryset(self):

        return JobApplication.objects.filter(
            job_seeker__user=self.request.user
        )


class JobApplicationRetrieveDeleteView(RetrieveDestroyAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def get_queryset(self):

        return JobApplication.objects.filter(
            job_seeker__user=self.request.user
        )

    def perform_destroy(self, instance):

        if instance.status != 'applied':
            raise PermissionDenied(
                "You cannot delete an application after employer review."
            )

        instance.delete()



class JobListView(ListAPIView):

    serializer_class = JobSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def get_queryset(self):
        return Job.objects.filter(
            status='published'
        )


class JobRetrieveView(RetrieveAPIView):

    serializer_class = JobSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def get_queryset(self):
        return Job.objects.filter(
            status='published'
        )