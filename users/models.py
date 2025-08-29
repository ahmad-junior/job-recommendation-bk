import os
import time
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.text import slugify

import common.models as common_models
import constants.choices as custom_choices


def user_resume_upload_path(instance: "Profile", filename: str) -> str:
    """
    Generate a unique upload path for user resumes.

    Path format:
        resumes/<username>_resume_<timestamp>_<uuid>.<ext>
    """
    ext = filename.split(".")[-1].lower()
    username = slugify(instance.user.username)
    timestamp = int(time.time())
    unique_id = uuid.uuid4().hex[:8]
    new_filename = f"{username}_resume_{timestamp}_{unique_id}.{ext}"
    return os.path.join("resumes", new_filename)


class User(common_models.BaseModel, AbstractUser):
    first_name = models.CharField(max_length=255, blank=True)  # type: ignore
    last_name = models.CharField(max_length=255, blank=True)  # type: ignore
    email = models.EmailField(unique=True)  # type: ignore
    contact_number = models.CharField(max_length=15, null=True, blank=True)  # type: ignore
    gender = models.CharField(
        max_length=20,
        choices=custom_choices.GENDER_CHOICES,
        default=custom_choices.GENDER_CHOICES[0][0],
    )  # type: ignore
    is_verified = models.BooleanField(default=False)  # type: ignore
    status = models.CharField(
        max_length=20,
        choices=custom_choices.USER_STATUS_CHOICES,
        default=custom_choices.USER_STATUS_CHOICES[0][0],
    )  # type: ignore
    is_admin = models.BooleanField(default=False)  # type: ignore
    profile_picture = models.TextField(null=True, blank=True)  # type: ignore
    token_version = models.PositiveIntegerField(default=0)  # type: ignore
    last_login_time = models.DateTimeField(auto_now=True)  # type: ignore
    login_attempts = models.PositiveIntegerField(default=0)  # type: ignore
    lockout_until = models.DateTimeField(null=True, blank=True)  # type: ignore
    is_job_seeker = models.BooleanField(default=False)  # type: ignore
    is_employer = models.BooleanField(default=False)  # type: ignore
    about = models.TextField(null=True, blank=True)  # type: ignore
    current_job_title = models.CharField(max_length=255, null=True, blank=True)  # type: ignore
    country = models.CharField(max_length=255, null=True, blank=True)  # type: ignore
    city = models.CharField(max_length=255, null=True, blank=True)  # type: ignore
    current_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # type: ignore
    expected_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # type: ignore

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    @property
    def name(self):
        """Returns the full name of the user."""
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return f"{self.first_name} {self.last_name} | ({self.email})"

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"


class Skill(common_models.BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="skills")  # type: ignore
    name = models.CharField(max_length=255)  # type: ignore
    level = models.CharField(
        max_length=50,
        choices=custom_choices.SKILL_LEVEL_CHOICES,
        default=custom_choices.SKILL_LEVEL_CHOICES[0][0],
    )  # type: ignore

    def __str__(self):
        return f"{self.user.name} | {self.name}"

    class Meta:
        unique_together = ("user", "name")
        verbose_name = "Skill"
        verbose_name_plural = "Skills"


class Education(common_models.BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="educations")  # type: ignore
    institution = models.CharField(max_length=255)  # type: ignore
    degree = models.CharField(max_length=255)  # type: ignore
    field_of_study = models.CharField(max_length=255, null=True, blank=True)  # type: ignore
    start_date = models.DateField()  # type: ignore
    end_date = models.DateField()  # type: ignore

    def __str__(self):
        return f"{self.degree} at {self.institution}"

    class Meta:
        verbose_name = "Education"
        verbose_name_plural = "Education"


class Experience(common_models.BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="experiences")  # type: ignore
    job_title = models.CharField(max_length=255)  # type: ignore
    company = models.CharField(max_length=255)  # type: ignore
    start_date = models.DateField()  # type: ignore
    end_date = models.DateField(null=True, blank=True)  # type: ignore
    currently_working = models.BooleanField(default=False)  # type: ignore
    description = models.TextField(null=True, blank=True)  # type: ignore

    def __str__(self):
        return f"{self.job_title} at {self.company}"

    class Meta:
        verbose_name = "Experience"
        verbose_name_plural = "Experiences"


class Language(common_models.BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="languages")  # type: ignore
    name = models.CharField(max_length=255)  # type: ignore
    proficiency = models.CharField(
        max_length=50,
        choices=custom_choices.LANGUAGE_PROFICIENCY_CHOICES,
        default=custom_choices.LANGUAGE_PROFICIENCY_CHOICES[0][0],
    )  # type: ignore

    def __str__(self):
        return f"{self.user.first_name} | {self.name}"

    class Meta:
        verbose_name = "Language"
        verbose_name_plural = "Languages"


class Profile(common_models.BaseModel):

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")  # type: ignore
    resume = models.FileField(upload_to=user_resume_upload_path, null=True, blank=True)  # type: ignore
    portfolio_url = models.URLField(null=True, blank=True)  # type: ignore
    linkedin_url = models.URLField(null=True, blank=True)  # type: ignore
    github_url = models.URLField(null=True, blank=True)  # type: ignore
    facebook_url = models.URLField(null=True, blank=True)  # type: ignore
    twitter_url = models.URLField(null=True, blank=True)  # type: ignore

    def __str__(self):
        return f"Profile of {self.user.email}"

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def save(self, *args, **kwargs):
        try:
            this = Profile.objects.get(pk=self.pk)
            if this.resume != self.resume and this.resume:
                if os.path.isfile(this.resume.path):
                    os.remove(this.resume.path)
        except Profile.DoesNotExist:
            pass
        super().save(*args, **kwargs)
