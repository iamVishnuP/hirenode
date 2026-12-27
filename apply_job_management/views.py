
from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveDestroyAPIView
from rest_framework import authentication
from rest_framework.exceptions import PermissionDenied

from apply_job_management.models import JobApplication
from apply_job_management.serializers import JobApplicationSerializer

from accounts.permissions import IsJobSeeker

from job_management.models import Job


class JobApplicationCreateView(CreateAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsJobSeeker]

    def perform_create(self, serializer):

        job_obj = Job.objects.get(
            id=self.kwargs['pk'],
            status='published'
        )

        job_seeker_profile = self.request.user.job_seeker_profile

        serializer.save(
            job=job_obj,
            job_seeker=job_seeker_profile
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
