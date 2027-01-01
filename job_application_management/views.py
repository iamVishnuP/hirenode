
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail

from rest_framework.generics import ListAPIView,RetrieveAPIView,UpdateAPIView,ListCreateAPIView, RetrieveUpdateDestroyAPIView,CreateAPIView
from rest_framework import authentication
from rest_framework.exceptions import ValidationError

from accounts.permissions import IsEmployer

from apply_job_management.models import JobApplication
from apply_job_management.serializers import JobApplicationSerializer

from job_application_management.models import ApplicationStatusHistory,Interview,CandidateAIEvaluation
from job_application_management.serializers import ApplicationStatusUpdateSerializer,InterviewSerializer,CandidateAIEvaluationSerializer
from job_application_management.ai_matching import evaluate_candidate



class JobApplicantsListView(ListAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):

        return JobApplication.objects.filter(
            job__id=self.kwargs['pk'],
            job__employer__user=self.request.user
        )


class JobApplicationRetrieveView(RetrieveAPIView):

    serializer_class = JobApplicationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):

        return JobApplication.objects.filter(
            job__employer__user=self.request.user
        )


class ApplicationStatusUpdateView(UpdateAPIView):

    serializer_class = ApplicationStatusUpdateSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):
        return JobApplication.objects.filter(
            job__employer__user=self.request.user
        )

    def perform_update(self, serializer):

        job_application = self.get_object()
        old_status = job_application.status

        updated_application = serializer.save()

        if old_status != updated_application.status:

            ApplicationStatusHistory.objects.create(
                job_application=updated_application,
                status=updated_application.status
            )

            send_mail(
                subject="HIRENODE - APPLICATION STATUS UPDATE",
                message=(
                    f"Hello {updated_application.job_seeker.user.username},\n\n"
                    f"Your application for the position "
                    f"'{updated_application.job.title}' at "
                    f"'{updated_application.job.company_name}' "
                    f"has been updated.\n\n"
                    f"New Application Status: {updated_application.status}\n\n"
                    "Please log in to Hirenode to view your application details.\n\n"
                    "Regards,\n"
                    "Hirenode Team"
                ),
                from_email=None,
                recipient_list=[updated_application.job_seeker.user.email],
                fail_silently=False
            )



class InterviewListCreateView(ListCreateAPIView):

    serializer_class = InterviewSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):
        return Interview.objects.filter(
            job_application__id=self.kwargs['pk'],
            job_application__job__employer__user=self.request.user
        )

    def perform_create(self, serializer):

        job_application = get_object_or_404(
            JobApplication,
            id=self.kwargs['pk'],
            job__employer__user=self.request.user
        )

        interview = serializer.save(
            job_application=job_application
        )

        send_mail(
            subject="HIRENODE - INTERVIEW SCHEDULED",
            message=(
                f"Hello {job_application.job_seeker.user.username},\n\n"
                f"An interview has been scheduled for your application "
                f"for the position '{job_application.job.title}'.\n\n"
                f"Interview Date: {interview.interview_date}\n"
                f"Interview Time: {interview.interview_time}\n"
                f"Interview Mode: {interview.interview_mode}\n"
                f"Interview Location / Meeting URL: "
                f"{interview.interview_location}\n\n"
                "Please be available at the scheduled time.\n\n"
                "Regards,\n"
                "Hirenode Team"
            ),
            from_email=None,
            recipient_list=[job_application.job_seeker.user.email],
            fail_silently=False
        )


class InterviewRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):

    serializer_class = InterviewSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):
        return Interview.objects.filter(
            job_application__job__employer__user=self.request.user
        )

    def perform_update(self, serializer):

        interview = serializer.save()

        job_application = interview.job_application

        send_mail(
            subject="HIRENODE - INTERVIEW SCHEDULE UPDATED",
            message=(
                f"Hello {job_application.job_seeker.user.username},\n\n"
                f"The interview schedule for your application "
                f"for the position '{job_application.job.title}' "
                "has been updated.\n\n"
                f"Interview Date: {interview.interview_date}\n"
                f"Interview Time: {interview.interview_time}\n"
                f"Interview Mode: {interview.interview_mode}\n"
                f"Interview Location / Meeting URL: "
                f"{interview.interview_location}\n\n"
                "Please note the updated schedule.\n\n"
                "Regards,\n"
                "Hirenode Team"
            ),
            from_email=None,
            recipient_list=[job_application.job_seeker.user.email],
            fail_silently=False
        )




class CandidateAIEvaluationView(CreateAPIView):

    serializer_class = CandidateAIEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def perform_create(self, serializer):

        job_application = get_object_or_404(
            JobApplication,
            id=self.kwargs['pk'],
            job__employer__user=self.request.user
        )

        # Prevent repeated AI evaluation calls

        if CandidateAIEvaluation.objects.filter(
            job_application=job_application
        ).exists():

            raise ValidationError(
                "This application has already been evaluated."
            )

        try:

            result = evaluate_candidate(job_application)

            job = job_application.job

            job_requirements_snapshot = {
                "job_title": job.title,
                "description": job.description,
                "responsibilities": job.responsibilities,
                "qualifications": job.qualifications,
                "required_skills": list(
                    job.required_skills.values_list(
                        "name",
                        flat=True
                    )
                ),
                "minimum_experience": job.experience_min,
                "maximum_experience": job.experience_max
            }

            serializer.save(
                job_application=job_application,
                match_score=result["match_score"],
                evaluation_result=result["evaluation_result"],
                job_requirements_snapshot=job_requirements_snapshot
            )

        except Exception as e:

            raise ValidationError(
                f"AI evaluation failed: {str(e)}"
            )



class CandidateAIEvaluationRetrieveView(RetrieveAPIView):

    serializer_class = CandidateAIEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsEmployer]

    def get_queryset(self):

        return CandidateAIEvaluation.objects.filter(
            job_application__id=self.kwargs['pk'],
            job_application__job__employer__user=self.request.user
        )