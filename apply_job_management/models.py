
from django.db import models

from accounts.models import JobSeekerProfile
from job_management.models import Job


class JobApplication(models.Model):

    APPLICATION_STATUS = [
        ("applied", "Applied"),
        ("under_review", "Under Review"),
        ("shortlisted", "Shortlisted"),
        ("rejected", "Rejected"),
        ("selected", "Selected"),
    ]

    job_seeker = models.ForeignKey(
        JobSeekerProfile,
        on_delete=models.CASCADE,
        related_name="applications"
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="applications"
    )

    resume = models.FileField(upload_to="job_applications/resumes/")

    cover_letter = models.TextField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS,
        default="applied"
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job_seeker", "job"],
                name="unique_job_application"
            )
        ]
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.job_seeker.user.username} - {self.job.title}"
