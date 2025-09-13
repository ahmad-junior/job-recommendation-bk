import os
from typing import Any, Dict, cast

from django.contrib.auth.hashers import make_password
from django.core.validators import RegexValidator
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

import common.exceptions as custom_exceptions
import constants.choices as custom_choices
import constants.notification_messages as notification_messages
import constants.regex as custom_regex
import constants.response_messages as response_messages
import constants.utils as const_utils
import notifications.api.persistence as notification_persistence
import users.api.persistence as user_persistence
import users.helpers.otp_manager as otp_manager
import users.models as user_models


class RegisterSerializer(serializers.Serializer):
    """
    Serializer for user registration with necessary fields.
    """

    first_name = serializers.CharField(max_length=255, required=True)
    last_name = serializers.CharField(max_length=255, required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[
            RegexValidator(
                regex=custom_regex.PASSWORD_REGEX,
                message=response_messages.PASSWORD_ERROR_MESSAGE,
            )
        ],
    )
    gender = serializers.ChoiceField(choices=custom_choices.GENDER_CHOICES, required=True)
    is_employer = serializers.BooleanField(default=False, required=False)
    is_job_seeker = serializers.BooleanField(default=False, required=False)

    def validate_email(self, value):
        """Ensure email is unique."""

        if user_persistence.UserPersistence.check_user_exists(email=value):
            raise custom_exceptions.UserFoundException()
        return value

    def create(self, validated_data):
        """Create a new user using the persistence layer."""
        return user_persistence.UserPersistence.create_user(validated_data)


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login and token generation.
    """

    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate user credentials and handle login attempts and lockout.

        Args:
        - attrs (dict): The attributes to validate.

        Returns:
        - dict: The validated data with tokens.
        """
        email = cast(str, attrs.get("email"))
        password = cast(str, attrs.get("password"))

        user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))

        if not user:
            raise PermissionDenied(response_messages.INVALID_CREDENTIALS_MESSAGE)

        user_persistence.UserPersistence.check_lockout(user)

        if not user.check_password(password):
            user_persistence.UserPersistence.handle_failed_login_attempt(user)

        if not user.is_verified:
            raise custom_exceptions.NotVerifiedUserException()

        if user.status != "active":
            raise custom_exceptions.InactiveUserException()

        user_persistence.UserPersistence.update_user_login_time(user=user)

        notification_persistence.NotificationPersistence.create_notification(
            {"user": user.id, **notification_messages.NOTIFICATION_MESSAGES["LOGIN_SUCCESS"]}  # type: ignore[attr-defined]
        )

        return user_persistence.UserPersistence.generate_tokens(user)


class RequestOTPSerializer(serializers.Serializer):
    """
    Serializer for requesting OTP based on the user's email.
    """

    email = serializers.EmailField(required=True)

    def validate_email(self, value: str) -> str:
        """
        Validate that the user exists by email.

        Args:
            value (str): The email provided by the user.

        Returns:
            str: The validated email.

        Raises:
            custom_exceptions.UserNotFoundException: If no user exists with the provided email.
        """
        user = user_persistence.UserPersistence.check_user_exists(value)
        if not user:
            raise custom_exceptions.UserNotFoundException()
        return value

    def create(self, validated_data: Dict[str, str]) -> Dict[str, str] | int | None:
        """
        Create an OTP for the user and handle rate limiting.

        Args:
            validated_data (dict): The validated input data.

        Returns:
            dict: The response containing the OTP or the status message.

        Raises:
            custom_exceptions.CustomException: If there are too many OTP requests.
        """
        email = cast(str, validated_data.get("email"))

        otp_manager_ins = otp_manager.OTPManager()

        try:
            user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))
            otp = otp_manager_ins.set_otp(email)
            otp_manager_ins.send_otp(otp=otp, user=user)
        except ValueError as e:
            raise custom_exceptions.ServerException(detail=str(e))

        return response_messages.OTP_SENT_MESSAGE


class VerifyEmailSerializer(serializers.Serializer):
    """
    Serializer for the user to verify it's email.
    """

    email = serializers.EmailField(required=True)
    otp = serializers.CharField(required=True)

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure user exists and validate OTP."""
        email = cast(str, attrs.get("email"))
        otp = cast(str, attrs.get("otp"))

        user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))

        if not user:
            raise custom_exceptions.UserNotFoundException()

        otp_manager_ins = otp_manager.OTPManager()
        check_otp = otp_manager_ins.verify_otp(user_identifier=email, otp=int(otp))

        if not check_otp:
            raise custom_exceptions.InvalidOTPException()

        if user.is_verified:
            raise PermissionDenied(response_messages.ALREADY_VERIFIED_USER_MESSAGE)

        return attrs

    def save(self) -> None:
        """Update the user's password if OTP is correct."""
        email = self.validated_data["email"]

        user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))
        user.is_verified = True
        user.save()

        notification_persistence.NotificationPersistence.create_notification(
            {"user": user.id, **notification_messages.NOTIFICATION_MESSAGES["EMAIL_VERIFIED"]}  # type: ignore[attr-defined]
        )


class ForgetPasswordSerializer(serializers.Serializer):
    """
    Serializer for the Forget Password.
    """

    email = serializers.EmailField(required=True)
    otp = serializers.CharField(required=True)
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[
            RegexValidator(
                regex=custom_regex.PASSWORD_REGEX,
                message=response_messages.PASSWORD_ERROR_MESSAGE,
            )
        ],
    )

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure user exists and validate OTP."""
        email = cast(str, attrs.get("email"))
        password = cast(str, attrs.get("password"))
        otp = cast(str, attrs.get("otp"))

        user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))

        if not user:
            raise custom_exceptions.UserNotFoundException()

        if user.check_password(password):
            raise custom_exceptions.SamePasswordException()

        otp_manager_ins = otp_manager.OTPManager()
        check_otp = otp_manager_ins.verify_otp(user_identifier=email, otp=int(otp))

        if not check_otp:
            raise custom_exceptions.InvalidOTPException()

        return attrs

    def save(self) -> None:
        """Update the user's password if OTP is correct."""
        email = self.validated_data["email"]
        password = self.validated_data["password"]

        user = cast(user_models.User, user_persistence.UserPersistence.get_user_by_email(email))
        user.password = make_password(password)
        user.save()

        notification_persistence.NotificationPersistence.create_notification(
            {"user": user.id, **notification_messages.NOTIFICATION_MESSAGES["FORGOT_PASSWORD"]}  # type: ignore[attr-defined]
        )


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing the user's password.
    """

    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[
            RegexValidator(
                regex=custom_regex.PASSWORD_REGEX,
                message=response_messages.PASSWORD_ERROR_MESSAGE,
            )
        ],
    )

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure the old password is correct."""
        user = cast(user_models.User, self.context["request"].user)

        if attrs["old_password"] == attrs["new_password"]:
            raise custom_exceptions.SamePasswordException()

        if not user.check_password(attrs["old_password"]):
            raise custom_exceptions.InvalidCredentialsException()

        return attrs

    def save(self) -> None:
        """Update the user's password."""
        user = cast(user_models.User, self.context["request"].user)
        user.password = make_password(self.validated_data["new_password"])
        user.save()

        notification_persistence.NotificationPersistence.create_notification(
            {"user": user.id, **notification_messages.NOTIFICATION_MESSAGES["PASSWORD_CHANGED"]}  # type: ignore[attr-defined]
        )


class TokenResponseSerializer(serializers.Serializer):
    """
    Serializer for the TokenResponse class to return the token data as JSON.
    """

    id = serializers.IntegerField()
    name = serializers.CharField()
    isEmployer = serializers.CharField()
    isJobSeeker = serializers.CharField()
    isAdmin = serializers.CharField()
    access = serializers.CharField()
    refresh = serializers.CharField()


class UserBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.User
        fields = ["id", "first_name", "last_name", "email"]


class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True, required=False)
    username = serializers.CharField(write_only=True, required=False)
    is_admin = serializers.BooleanField(required=False, default=False)
    is_employer = serializers.BooleanField(required=False, default=False)
    is_job_seeker = serializers.BooleanField(required=False, default=False)

    class Meta:
        model = user_models.User
        fields = [
            "id",
            "first_name",
            "last_name",
            "email",
            "contact_number",
            "gender",
            "is_verified",
            "status",
            "profile_picture",
            "is_job_seeker",
            "is_employer",
            "is_admin",
            "about",
            "current_job_title",
            "country",
            "city",
            "current_salary",
            "expected_salary",
            "password",
            "username",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        roles = [attrs.get("is_admin"), attrs.get("is_employer"), attrs.get("is_job_seeker")]
        if sum(bool(r) for r in roles) != 1:
            raise serializers.ValidationError("Exactly one role must be selected.")

        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "Password is required for new users."})

        if self.instance is not None and "password" in attrs:
            raise serializers.ValidationError({"password": "Password cannot be updated here."})

        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        username = validated_data.pop("username", None)

        if not username and "email" in validated_data:
            username = validated_data["email"].split("@")[0]
        validated_data["username"] = username

        user = user_models.User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.Skill
        fields = ["id", "user", "name", "level"]
        read_only_fields = ["id", "user"]


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.Education
        fields = ["id", "user", "institution", "degree", "field_of_study", "start_date", "end_date"]
        read_only_fields = ["id", "user"]


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.Experience
        fields = [
            "id",
            "user",
            "job_title",
            "company",
            "start_date",
            "end_date",
            "currently_working",
            "description",
        ]
        read_only_fields = ["id", "user"]


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.Language
        fields = ["id", "user", "name", "proficiency"]
        read_only_fields = ["id", "user"]


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = user_models.Profile
        fields = [
            "id",
            "user",
            "resume",
            "portfolio_url",
            "linkedin_url",
            "github_url",
            "facebook_url",
            "twitter_url",
        ]
        read_only_fields = ["id", "user"]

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
