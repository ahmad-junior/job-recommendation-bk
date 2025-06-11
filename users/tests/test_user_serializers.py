from contextlib import ExitStack
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.forms.models import model_to_dict
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied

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
                patch("users.api.persistence.UserPersistence.check_lockout", return_value=None)
            )
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.generate_tokens",
                    return_value={"access": "access_token", "refresh": "refresh_token"},
                )
            )

            serializer = user_serializers.UserLoginSerializer(
                data={
                    "email": self.valid_user_data["email"],
                    "password": self.valid_user_data["password"],
                }
            )
            assert serializer.is_valid(), serializer.errors
            assert serializer.validated_data["access"] == "access_token"
            assert serializer.validated_data["refresh"] == "refresh_token"

    def test_login_serializer_unverified_user(self):
        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.not_verified_user,
            ),
            patch("users.api.persistence.UserPersistence.check_lockout", return_value=None),
        ):

            serializer = user_serializers.UserLoginSerializer(
                data={
                    "email": self.not_verified_user.email,
                    "password": self.not_verified_user.password,
                }
            )

            with pytest.raises(PermissionDenied) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.UNVERIFIED_USER_MESSAGE

    def test_login_serializer_invalid_password_under_limit(self):
        """
        Should raise AuthenticationFailed when login attempts are below threshold.
        """
        self.not_verified_user.login_attempts = 1
        self.not_verified_user.is_verified = True
        self.not_verified_user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.not_verified_user,
            ),
            patch(
                "users.api.persistence.UserPersistence.handle_failed_login_attempt",
                side_effect=AuthenticationFailed(response_messages.INVALID_CREDENTIALS_MESSAGE),
            ),
        ):

            serializer = user_serializers.UserLoginSerializer(
                data={"email": self.not_verified_user.email, "password": "wrongpassword"}
            )

            with pytest.raises(AuthenticationFailed) as exc_info:
                serializer.is_valid(raise_exception=True)

            assert str(exc_info.value.detail) == response_messages.INVALID_CREDENTIALS_MESSAGE

    def test_login_serializer_account_locked(self):
        """
        Should raise PermissionDenied when login attempts exceed threshold.
        """
        self.not_verified_user.login_attempts = 5
        self.not_verified_user.is_verified = True
        self.not_verified_user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.not_verified_user,
            ),
            patch(
                "users.api.persistence.UserPersistence.handle_failed_login_attempt",
                side_effect=PermissionDenied(response_messages.ACCOUNT_LOCKED_MESSAGE),
            ),
        ):

            serializer = user_serializers.UserLoginSerializer(
                data={"email": self.not_verified_user.email, "password": "wrongpassword"}
            )

            with pytest.raises(PermissionDenied) as exc_info:
                serializer.is_valid(raise_exception=True)

            assert str(exc_info.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE

    def test_login_serializer_max_wrong_attempts(self):
        self.not_verified_user.login_attempts = 5
        self.not_verified_user.is_verified = True
        self.not_verified_user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.not_verified_user,
            ),
            patch(
                "users.api.persistence.UserPersistence.check_lockout",
                side_effect=PermissionDenied(response_messages.ACCOUNT_LOCKED_MESSAGE),
            ),
        ):

            serializer = user_serializers.UserLoginSerializer(
                data={"email": self.not_verified_user.email, "password": "wrongpassword"}
            )

            with pytest.raises(PermissionDenied) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE

    def test_login_serializer_lockout(self):
        self.not_verified_user.lockout_until = timezone.now() + timedelta(minutes=5)
        self.not_verified_user.is_verified = True
        self.not_verified_user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.not_verified_user,
            ),
            patch(
                "users.api.persistence.UserPersistence.check_lockout",
                side_effect=PermissionDenied(response_messages.ACCOUNT_LOCKED_MESSAGE),
            ),
        ):

            serializer = user_serializers.UserLoginSerializer(
                data={
                    "email": self.not_verified_user.email,
                    "password": self.not_verified_user.password,
                }
            )

            with pytest.raises(PermissionDenied) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE
