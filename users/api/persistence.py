from typing import Any, Dict

from django.utils import timezone

import users.models as user_models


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
            User: The user object.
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
    def increment_failed_login_attempt(user: user_models.User) -> None:
        """
        Increment failed login attempts.
        """

        user.login_attempts += 1
        user.save()

    @staticmethod
    def is_locked(user: user_models.User) -> bool:
        """
        Check if the user's account is currently locked out.
        """
        return bool(user.lockout_until and timezone.now() < user.lockout_until)
