from datetime import timedelta
from typing import Any, Dict

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken

import constants.response_messages as response_messages
import constants.types as custom_types
import users.api.serializers as user_serializers
import users.models as user_models
from JRS import settings


class UserPersistence:
    """
    Handles database operations related to the User model.
    """

    @staticmethod
    def check_user_exists(email: str) -> bool:
        """
        Check if a user exists by their email.

        Args:
            email (str): The user's email.

        Returns:
            bool: True if the user exists, otherwise False.
        """
        return bool(user_models.User.objects.filter(email=email).exists())

    @staticmethod
    def get_user_by_email(email: str) -> user_models.User | None:
        """
        Retrieve a user by their email.

        Args:
            email (str): The user's email.

        Returns:
            User: The user object, or None if not found.
        """

        try:
            return user_models.User.objects.get(email=email)
        except user_models.User.DoesNotExist:
            return None

    @staticmethod
    def create_user(validated_data: Dict[str, Any]) -> user_models.User:
        """
        Create a new user in the database.

        Args:
            validated_data (dict): The validated user data.

        Returns:
            User: The created user object.
        """
        username = validated_data["email"].split("@")[0]
        return user_models.User.objects.create_user(
            username=username,
            email=validated_data["email"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            password=validated_data["password"],
            gender=validated_data.get("gender", ""),
            is_employer=validated_data.get("is_employer", False),
            is_job_seeker=validated_data.get("is_job_seeker", False),
        )

    @staticmethod
    def update_user_login_time(user: user_models.User) -> None:
        """
        Update last login time and reset login attempts.

        Note: Only call this method after a successful login.
        """
        user.last_login_time = timezone.now()
        user.login_attempts = 0
        user.save()

    @staticmethod
    def handle_failed_login_attempt(user: user_models.User) -> None:
        """
        Increment failed login attempts and lock the account if necessary.
        """
        user.login_attempts += 1
        max_attempts: int = int(settings.MAX_LOGIN_ATTEMPTS)
        lockout_time: int = int(settings.LOCKOUT_TIME)
        if user.login_attempts >= max_attempts:
            user.lockout_until = timezone.now() + timedelta(minutes=lockout_time)
            user.save()
            raise PermissionDenied(response_messages.ACCOUNT_LOCKED_MESSAGE)
        user.save()
        raise AuthenticationFailed(response_messages.INVALID_CREDENTIALS_MESSAGE)

    @staticmethod
    def check_lockout(user: user_models.User) -> None:
        """
        Check if the user's account is locked. If lockout time has passed,
        reset lockout fields. Otherwise, raise an exception.
        """
        lockout_until = user.lockout_until

        if not lockout_until:
            return

        if timezone.now() >= lockout_until:
            user.lockout_until = None
            user.login_attempts = 0
            user.save()
        else:
            raise PermissionDenied(response_messages.ACCOUNT_LOCKED_MESSAGE)

    @staticmethod
    @transaction.atomic
    def generate_tokens(user: user_models.User) -> Dict[str, Any]:
        """
        Generate JWT tokens for a user and embed token_version.
        Also increments token_version to invalidate older tokens.
        """

        user.token_version += 1
        user.save(update_fields=["token_version"])

        refresh_ins = RefreshToken.for_user(user)

        refresh_ins["token_version"] = user.token_version
        refresh_ins["status"] = user.status

        access_token = str(refresh_ins.access_token)  # type: ignore[attr-defined]

        token_response_ins = custom_types.TokenResponse(
            id=user.pk,
            name=user.name,
            isJobSeeker=user.is_job_seeker,
            isEmployer=user.is_employer,
            isAdmin=user.is_admin,
            access=access_token,
            refresh=str(refresh_ins),
        )
        serializer = user_serializers.TokenResponseSerializer(token_response_ins)

        return serializer.data
