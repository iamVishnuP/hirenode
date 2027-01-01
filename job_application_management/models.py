
from django.db import models

from apply_job_management.models import JobApplication


class ApplicationStatusHistory(models.Model):

    APPLICATION_STATUS = [
        ("applied", "Applied"),
        ("under_review", "Under Review"),
        ("shortlisted", "Shortlisted"),
        ("rejected", "Rejected"),
        ("selected", "Selected"),
    ]

    job_application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS
    )

    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_application} - {self.status}"

    class Meta:
        ordering = ["-changed_at"]


class Interview(models.Model):

    INTERVIEW_MODE = [
        ("online", "Online"),
        ("offline", "Offline"),
    ]

    job_application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="interviews"
    )

    interview_date = models.DateField()

    interview_time = models.TimeField()

    interview_mode = models.CharField(
        max_length=10,
        choices=INTERVIEW_MODE
    )

    interview_location = models.CharField(
        max_length=500,
        blank=True,
        null=True
    )

    interviewer_notes = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_application} - {self.interview_date}"

    class Meta:
        ordering = ["-interview_date", "-interview_time"]



class CandidateAIEvaluation(models.Model):

    job_application = models.OneToOneField(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="ai_evaluation"
    )

    match_score = models.PositiveSmallIntegerField()

    evaluation_result = models.JSONField()

    job_requirements_snapshot = models.JSONField()

    evaluated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"AI Evaluation - "
            f"{self.job_application.job_seeker.user.username} - "
            f"{self.job_application.job.title}"
        )

    class Meta:
        ordering = ["-evaluated_at"]