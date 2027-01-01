
from rest_framework import serializers

from job_application_management.models import ApplicationStatusHistory,Interview,CandidateAIEvaluation

from apply_job_management.models import JobApplication


class ApplicationStatusHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = ApplicationStatusHistory
        fields = '__all__'
        read_only_fields = [
            'id',
            'job_application',
            'changed_at'
        ]


class ApplicationStatusUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = JobApplication
        fields = ['status']


class InterviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = Interview
        fields = '__all__'
        read_only_fields = [
            'id',
            'job_application',
            'created_at'
        ]

    def validate(self, attrs):

        interview_mode = attrs.get(
            'interview_mode',
            getattr(self.instance, 'interview_mode', None)
        )

        interview_location = attrs.get(
            'interview_location',
            getattr(self.instance, 'interview_location', None)
        )

        if interview_mode in ['online', 'offline'] and not interview_location:
            raise serializers.ValidationError(
                "Interview location or meeting URL is required."
            )

        return attrs


class CandidateAIEvaluationSerializer(serializers.ModelSerializer):

    class Meta:
        model = CandidateAIEvaluation
        fields = '__all__'
        read_only_fields = [
            'id',
            'job_application',
            'match_score',
            'evaluation_result',
            'job_requirements_snapshot',
            'evaluated_at'
        ]