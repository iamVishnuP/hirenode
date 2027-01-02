
from rest_framework import serializers

from accounts.models import Skill

from job_management.models import Job


class JobSerializer(serializers.ModelSerializer):

    required_skills = serializers.SlugRelatedField(
    many=True,
    queryset=Skill.objects.all(),
    slug_field='name'
)

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = [
            'id',
            'employer',
            'company_name',
            'created_at',
            'updated_at'
        ]
