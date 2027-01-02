
from rest_framework.generics import CreateAPIView,UpdateAPIView,ListAPIView
from rest_framework import authentication


from accounts.serializers import EmployerSerializer,EmployerProfileSerializer,JobSeekerSerializer,JobSeekerProfileSerializer,SkillSerializer
from accounts.models import EmployerProfile,JobSeekerProfile,Skill
from accounts.permissions  import IsEmployer,IsJobSeeker


class EmployerSignUpView(CreateAPIView):
    serializer_class=EmployerSerializer


class JobSeekerSignUpView(CreateAPIView):
    serializer_class=JobSeekerSerializer


class EmployerProfileUpdateView(UpdateAPIView):
    serializer_class = EmployerProfileSerializer
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsEmployer]

   
    def get_queryset(self):
        return EmployerProfile.objects.filter(user=self.request.user)


class JobSeekerProfileUpdateView(UpdateAPIView):
    serializer_class = JobSeekerProfileSerializer
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsJobSeeker]

    def get_queryset(self):
        return JobSeekerProfile.objects.filter(user=self.request.user)


class SkillCreateView(CreateAPIView):
    serializer_class = SkillSerializer
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsEmployer]


class SkillListView(ListAPIView):
    serializer_class = SkillSerializer
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsEmployer|IsJobSeeker]
    queryset = Skill.objects.all()



