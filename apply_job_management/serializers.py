
from rest_framework import serializers

from apply_job_management.models import JobApplication

from job_management.models import Job
from job_management.serializers import JobSerializer

from job_application_management.serializers import ApplicationStatusHistorySerializer


class JobApplicationSerializer(serializers.ModelSerializer):


    job_seeker = serializers.StringRelatedField(read_only=True)

    job = serializers.SerializerMethodField(read_only=True)

    status_history = serializers.SerializerMethodField()


    class Meta:
        model = JobApplication
        fields = '__all__'
        read_only_fields = [
            'id',
            'job_seeker',
            'job',
            'status',
            'applied_at',
            'updated_at'
        ]
    def get_job(self, obj):

        job_obj = Job.objects.get(id=obj.job.id)

        serializer_instance = JobSerializer(job_obj)

        return serializer_instance.data

    def get_status_history(self, obj):

        history = obj.status_history.all()

        serializer_instance = ApplicationStatusHistorySerializer(
            history,
            many=True
        )

        return serializer_instance.data
