from typing import Any, Dict, Optional, cast

from django.core.validators import RegexValidator
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken

import common.exceptions as custom_exceptions
import constants.choices as custom_choices
import constants.regex as custom_regex
import constants.response_messages as response_messages
import users.api.persistence as user_persistence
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
        """
        email = cast(str, attrs.get("email"))
        password = cast(str, attrs.get("password"))

        user = user_persistence.UserPersistence.get_user_by_email(email)
        self._raise_if_invalid(user, password)

        refresh = RefreshToken.for_user(user)
        return {
            "id": user.pk,
            "name": user.name,
            "access": str(refresh.access_token),  # type: ignore[attr-defined]
            "refresh": str(refresh),
        }

    def _raise_if_invalid(self, user: Optional[user_models.User], password: str) -> None:
        """
        Raise appropriate exceptions for invalid login cases.
        """
        if not user or not user.check_password(password):
            if user:
                user_persistence.UserPersistence.increment_failed_login_attempt(user)
            raise custom_exceptions.InvalidCredentialsException()

        checks = {
            not user.is_verified: PermissionDenied(response_messages.UNVERIFIED_USER_MESSAGE),
            user_persistence.UserPersistence.is_locked(user): PermissionDenied(
                response_messages.ACCOUNT_LOCKED_MESSAGE
            ),
        }

        for condition, error in checks.items():
            if condition:
                raise error
