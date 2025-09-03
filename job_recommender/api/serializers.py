from rest_framework import serializers

import jobs.models as job_models
import users.models as user_models


class FeatureSkillSerializer(serializers.Serializer):
    """
    Serializer for user skill features.

    Represents individual skills by name for feature extraction
    in the recommendation system.
    """

    name = serializers.CharField()


class FeatureEducationSerializer(serializers.Serializer):
    """
    Serializer for user education features.

    Represents education data by degree obtained.
    """

    degree = serializers.CharField()


class FeatureExperienceSerializer(serializers.Serializer):
    """
    Serializer for user work experience features.

    Represents an experience record with start/end dates and
    whether the user is currently employed in that role.
    """

    start_date = serializers.DateField()
    end_date = serializers.DateField(allow_null=True)
    currently_working = serializers.BooleanField()


class UserFeatureSerializer(serializers.ModelSerializer):
    """
    Serializer for extracting structured user profile features.

    Aggregates skills, education history, and professional
    experiences into a unified schema for downstream
    recommendation models.
    """

    skills = FeatureSkillSerializer(many=True)
    educations = FeatureEducationSerializer(many=True)
    experiences = FeatureExperienceSerializer(many=True)

    class Meta:
        model = user_models.User
        fields = ["id", "skills", "educations", "experiences"]


class JobFeatureSerializer(serializers.ModelSerializer):
    """
    Serializer for extracting structured job features.

    Provides key attributes of job postings to be used in
    content-based recommendation algorithms.
    """

    class Meta:
        model = job_models.Job
        fields = ["id", "title", "description", "required_skills"]
