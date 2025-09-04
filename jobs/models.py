from django.db import models
from django.utils import timezone

import common.models as common_models
import constants.choices as custom_choices
from JRS import settings


class Job(common_models.BaseModel):
    """
    Represents a job in the system.
    """

    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posted_jobs",
        help_text="Admin who posted the job",
    )  # type: ignore

    title = models.CharField(max_length=255)  # type: ignore
    offering_company = models.CharField(max_length=255)  # type: ignore
    location = models.CharField(max_length=255)  # type: ignore
    description = models.TextField()  # type: ignore
    job_type = models.CharField(max_length=50, choices=custom_choices.JOB_TYPE_CHOICES, default=custom_choices.JOB_TYPE_CHOICES[0][0])  # type: ignore
    is_active = models.BooleanField(default=True)  # type: ignore
    salary_min = models.DecimalField(max_digits=10, decimal_places=2)  # type: ignore
    salary_max = models.DecimalField(max_digits=10, decimal_places=2)  # type: ignore
    required_skills = models.TextField(null=True, blank=True)  # type: ignore
    required_experience = models.CharField(max_length=255)  # type: ignore
    expires_at = models.DateTimeField(null=True, blank=True)  # type: ignore

    def is_expired(self):
        return self.expires_at and self.expires_at < timezone.now()

    def __str__(self):
        return f"{self.title} at {self.offering_company} ({self.location})"

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Job"
        verbose_name_plural = "Jobs"


class JobApplication(common_models.BaseModel):
    """
    Represents a job application in the system.
    """

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")  # type: ignore
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="job_applications"
    )  # type: ignore
    status = models.CharField(max_length=50, choices=custom_choices.APPLICATION_STATUS_CHOICES, default=custom_choices.APPLICATION_STATUS_CHOICES[0][0])  # type: ignore
    cover_letter = models.TextField(null=True, blank=True)  # type: ignore
    resume = models.FileField(upload_to="resumes/", null=True, blank=True)  # type: ignore

    class Meta:
        unique_together = ("job", "applicant")
        ordering = ["-created_at"]
        verbose_name = "Job Application"
        verbose_name_plural = "Job Applications"

    def __str__(self):
        return f"{self.applicant.name} applied for {self.job.title} ({self.status})"


class BookmarkedJob(common_models.BaseModel):
    """
    Represents a bookmarked job in the system.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarked_jobs"
    )  # type: ignore
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="bookmarked_by")  # type: ignore

    class Meta:
        unique_together = ("user", "job")
        ordering = ["-created_at"]
        verbose_name = "Bookmarked Job"
        verbose_name_plural = "Bookmarked Jobs"

    def __str__(self):
        return f"{self.user.name} bookmarked {self.job.title} at {self.job.offering_company}"
