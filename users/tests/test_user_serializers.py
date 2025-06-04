from contextlib import ExitStack
from unittest.mock import patch

import pytest
from django.forms.models import model_to_dict
from rest_framework.exceptions import PermissionDenied

import common.exceptions as custom_exceptions
import constants.response_messages as response_messages
import users.api.serializers as user_serializers
import users.tests.factories as user_factories


@pytest.mark.django_db
class TestUserSerializers:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.valid_user_data = user_factories.UserFactory.build(
            email="testvalidserializer@serializer.com", is_verified=True
        )
        self.valid_user_data = model_to_dict(self.valid_user_data)
        self.not_verified_user = user_factories.UserFactory.create(
            is_verified=False,
            lockout_until=None,
            login_attempts=0,
        )
        self.default_password = "Valid@1234"
        self.wrong_password = "wrong_password"

    def test_register_serializer_success(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.check_user_exists", return_value=False)
            )
            mock_create = stack.enter_context(
                patch("users.api.persistence.UserPersistence.create_user")
            )

            serializer = user_serializers.RegisterSerializer(data=self.valid_user_data)
            assert serializer.is_valid(), serializer.errors

            result = serializer.save()
            mock_create.assert_called_once()
            assert result is not None

    def test_register_serializer_error(self):
        with patch("users.api.persistence.UserPersistence.check_user_exists", return_value=True):
            serializer = user_serializers.RegisterSerializer(data=self.valid_user_data)

            with pytest.raises(custom_exceptions.UserFoundException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.USER_EXISTS_MESSAGE

    def test_login_serializer_valid(self):
        with ExitStack() as stack:
            stack.enter_context(patch("users.api.persistence.UserPersistence.get_user_by_email"))
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.is_locked", return_value=False)
            )

            serializer = user_serializers.UserLoginSerializer(
                data={
                    "email": self.valid_user_data["email"],
                    "password": self.valid_user_data["password"],
                }
            )
            assert serializer.is_valid(), serializer.errors

    def test_raise_if_invalid_user_none(self):
        serializer = user_serializers.UserLoginSerializer()
        with pytest.raises(custom_exceptions.InvalidCredentialsException):
            serializer._raise_if_invalid(None, self.wrong_password)

    def test_raise_if_invalid_wrong_password(self):
        serializer = user_serializers.UserLoginSerializer()
        user = self.not_verified_user
        with patch.object(user, "check_password", return_value=False):
            with patch(
                "users.api.persistence.UserPersistence.increment_failed_login_attempt"
            ) as mock_inc:
                with pytest.raises(custom_exceptions.InvalidCredentialsException):
                    serializer._raise_if_invalid(user, "wrong_password")
                mock_inc.assert_called_once_with(user)

    def test_raise_if_invalid_unverified_user(self):
        serializer = user_serializers.UserLoginSerializer()
        user = self.not_verified_user
        with patch.object(user, "check_password", return_value=True):
            with pytest.raises(PermissionDenied) as exc:
                serializer._raise_if_invalid(user, "correct_password")
            assert str(exc.value.detail) == response_messages.UNVERIFIED_USER_MESSAGE

    def test_raise_if_invalid_locked_user(self):
        serializer = user_serializers.UserLoginSerializer()
        user = self.not_verified_user
        user.is_verified = True
        with (
            patch.object(user, "check_password", return_value=True),
            patch("users.api.persistence.UserPersistence.is_locked", return_value=True),
        ):
            with pytest.raises(PermissionDenied) as exc:
                serializer._raise_if_invalid(user, "correct_password")
            assert str(exc.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE

    def test_raise_if_invalid_success(self):
        serializer = user_serializers.UserLoginSerializer()
        user = self.not_verified_user
        user.is_verified = True
        with (
            patch.object(user, "check_password", return_value=True),
            patch("users.api.persistence.UserPersistence.is_locked", return_value=False),
        ):
            serializer._raise_if_invalid(user, "correct_password")
