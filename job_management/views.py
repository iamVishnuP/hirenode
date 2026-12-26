
from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView
from rest_framework import authentication

from job_management.models import Job
from job_management.serializers import JobSerializer

from accounts.permissions import IsEmployer


class JobCreateListView(CreateAPIView, ListAPIView):

    serializer_class = JobSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):
        return Job.objects.filter(employer__user=self.request.user)

    def perform_create(self, serializer):
        employer_profile = self.request.user.employer_profile

        serializer.save(
            employer=employer_profile,
            company_name=employer_profile.company_name
        )


class JobRetrieveUpdateDeleteView (RetrieveAPIView,UpdateAPIView,DestroyAPIView):

    serializer_class = JobSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):
        return Job.objects.filter(employer__user=self.request.user)
