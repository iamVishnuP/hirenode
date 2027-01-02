from accounts.models import EmployerProfile,JobSeekerProfile,User,Skill

from rest_framework.serializers import ModelSerializer
from rest_framework import serializers


class EmployerSerializer(ModelSerializer):

    class Meta:
        model=User
        fields=["id","username","email","password","phone","role"]
        read_only_fields=['id','role']
    def create(self, validated_data):
        return User.objects.create_user(**validated_data,role='employer')


class JobSeekerSerializer(EmployerSerializer):

    def create(self, validated_data):
        return User.objects.create_user(**validated_data,role='job_seeker')

    

class EmployerProfileSerializer(ModelSerializer):

    class Meta:
        model=EmployerProfile
        fields='__all__'
        read_only_fields=["id","user","created_at","updated_at"]


class JobSeekerProfileSerializer(ModelSerializer):

    skills = serializers.SlugRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        slug_field='name'
    )

    class Meta:
        model=JobSeekerProfile
        fields='__all__'
        read_only_fields=["id","user","created_at","updated_at"]



class SkillSerializer(ModelSerializer):

    class Meta:
        model=Skill
        fields='__all__'
        read_only_fields=["id","created_at","updated_at"]

    def validate_name(self, value):
        value = value.strip()

        if Skill.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError(
                "This skill already exists."
            )

        return value

