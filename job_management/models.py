
from django.db import models

from accounts.models import EmployerProfile, Skill


class Job(models.Model):

    EMPLOYMENT_TYPES = [
        ("full_time", "Full Time"),
        ("part_time", "Part Time"),
        ("contract", "Contract"),
        ("internship", "Internship"),
    ]

    WORK_MODES = [
        ("onsite", "On-site"),
        ("remote", "Remote"),
        ("hybrid", "Hybrid"),
    ]

    JOB_STATUSES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("closed", "Closed"),
    ]

    employer = models.ForeignKey(
        EmployerProfile,
        on_delete=models.CASCADE,
        related_name="jobs"
    )

    company_name = models.CharField(max_length=255)

    title = models.CharField(max_length=200)

    description = models.TextField()

    responsibilities = models.TextField()

    qualifications = models.TextField()

    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPES
    )

    experience_min = models.PositiveIntegerField(default=0)

    experience_max = models.PositiveIntegerField()

    location = models.CharField(max_length=255)

    work_mode = models.CharField(
        max_length=20,
        choices=WORK_MODES
    )

    salary_min = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    salary_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    number_of_vacancies = models.PositiveIntegerField(default=1)

    required_skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name="jobs"
    )

    application_deadline = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=JOB_STATUSES,
        default="draft"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]
