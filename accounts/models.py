
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.db.models.functions import Lower
from django.core.mail import send_mail


# User Model

class User(AbstractUser):

    ROLE_CHOICES = (
        ('employer', 'Employer'),
        ('job_seeker', 'Job Seeker'),
    )

    email = models.EmailField(
        unique=True
    )

    phone = models.CharField(
        max_length=15,
        unique=True
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    def __str__(self):
        return self.username


# Employer Profile

class EmployerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employer_profile"
    )

    company_name = models.CharField(
        max_length=255, null=True, blank=True
    )

    recruiter_designation = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    recruiter_experience = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.company_name} - {self.user.username}"


# Job Seeker Profile

class JobSeekerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="job_seeker_profile"
    )

    summary = models.TextField(
        blank=True,
        null=True
    )

    education = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    location = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    experience_years = models.PositiveIntegerField(
        default=0
    )

    linkedin_url = models.URLField(
        blank=True,
        null=True
    )

    portfolio_url = models.URLField(
        blank=True,
        null=True
    )

    skills = models.ManyToManyField(
        'Skill',
        blank=True,
        related_name="job_seekers"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.user.username} - Job Seeker"


# Skill Model
class Skill(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_skill_name_ci"
            )
        ]

    def __str__(self):
        return self.name


# Signals

def create_employer_profile(sender, instance, created, **kwargs):

    if created and instance.role == "employer":

          EmployerProfile.objects.create(user=instance)


def create_job_seeker_profile(sender, instance, created, **kwargs):

    if created and instance.role == "job_seeker":

        JobSeekerProfile.objects.create(user=instance)


def send_invitation_email(sender, instance, created, **kwargs):

    if created and instance.role == "job_seeker":

        send_mail(
            "HIRENODE ACCOUNT CREATION INVITATION",
            f"Hey {instance.username}, "
            "You have successfully created an account in Hirenode.",
            None,
            [instance.email]
        )


post_save.connect(create_employer_profile, sender=User)
post_save.connect(create_job_seeker_profile, sender=User)
post_save.connect(send_invitation_email, sender=User)
