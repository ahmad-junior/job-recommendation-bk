from django.core.validators import RegexValidator
from rest_framework import serializers

import common.exceptions as custom_exceptions
import constants.choices as custom_choices
import constants.regex as custom_regex
import constants.response_messages as constants
import users.api.persistence as user_persistence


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
                message=constants.PASSWORD_ERROR_MESSAGE,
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
