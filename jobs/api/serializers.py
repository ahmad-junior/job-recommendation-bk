import os

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

import constants.utils as const_utils
import jobs.models as job_models
import users.api.serializers as user_serializers


class JobSerializer(serializers.ModelSerializer):
    is_expired = serializers.SerializerMethodField()
    is_admin = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()
    is_applied = serializers.SerializerMethodField()
    bookmark_id = serializers.SerializerMethodField()

    admin = user_serializers.UserBriefSerializer(read_only=True)

    class Meta:
        model = job_models.Job
        fields = "__all__"
        read_only_fields = ["created_at", "is_expired", "is_admin", "admin"]

    def get_is_expired(self, obj):
        return obj.is_expired()

    def get_is_admin(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            return obj.admin_id == request.user.id
        return False

    def get_is_favorite(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            return job_models.BookmarkedJob.objects.filter(user=request.user, job=obj).exists()
        return False

    def get_is_applied(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            return job_models.JobApplication.objects.filter(
                applicant=request.user, job=obj
            ).exists()
        return False

    def get_bookmark_id(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            bookmarked_job = job_models.BookmarkedJob.objects.filter(
                user=request.user, job=obj
            ).first()
            return bookmarked_job.id if bookmarked_job else None
        return None

    def create(self, validated_data):
        """
        Automatically assign the current user as admin on job creation.
        """
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["admin"] = request.user
        return super().create(validated_data)


class JobApplicationSerializer(serializers.ModelSerializer):
    applicant_name = serializers.CharField(source="applicant.name", read_only=True)
    job_title = serializers.CharField(source="job.title", read_only=True)
    offering_company = serializers.CharField(source="job.offering_company", read_only=True)

    class Meta:
        model = job_models.JobApplication
        fields = [
            "id",
            "applicant_name",
            "job_title",
            "status",
            "resume",
            "cover_letter",
            "offering_company",
            "created_at",
            "updated_at",
            "job",
        ]
        read_only_fields = ["created_at", "updated_at", "applicant_name", "job_title"]

    def validate_resume(self, value):

        if not value:
            return value

        if value.size > const_utils.RESUME_ALLOWED_SIZE:
            raise serializers.ValidationError(
                f"Resume file size should not exceed {const_utils.RESUME_ALLOWED_SIZE // (1024 * 1024)}MB."
            )

        ext = os.path.splitext(value.name)[1].lower()
        if ext not in const_utils.RESUME_ALLOWED_EXTENSIONS:
            raise serializers.ValidationError("Only .pdf, .doc, or .docx files are allowed.")

        return value

    def create(self, validated_data):
        """
        Automatically assign the current user as applicant on job application creation.
        Raises a ValidationError if the application already exists.
        """
        request = self.context.get("request")
        user = request.user if request and hasattr(request, "user") else None
        job = validated_data.get("job")

        if user and job:
            if job_models.JobApplication.objects.filter(applicant=user, job=job).exists():
                raise ValidationError({"detail": "You have already applied for this job."})

            validated_data["applicant"] = user

        return super().create(validated_data)


class BookmarkedJobSerializer(serializers.ModelSerializer):
    job = serializers.PrimaryKeyRelatedField(queryset=job_models.Job.objects.all(), write_only=True)
    job_details = JobSerializer(source="job", read_only=True)
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = job_models.BookmarkedJob
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "user"]

    def create(self, validated_data):
        """
        Automatically assign the current user as the bookmark owner.
        """
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["user"] = request.user
        return super().create(validated_data)
