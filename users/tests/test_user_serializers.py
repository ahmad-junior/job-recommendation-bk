from contextlib import ExitStack
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.forms.models import model_to_dict
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied, ValidationError
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

import common.exceptions as custom_exceptions
import constants.response_messages as response_messages
import users.api.serializers as user_serializers
import users.tests.factories as user_factories


@pytest.mark.django_db
class TestUserSerializers:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.default_password = "Valid@1234"
        self.not_registered_user = "notregister@test.com"
        self.user = user_factories.UserFactory.create(
            is_admin=False, is_verified=True, status="active"
        )
        self.user.set_password(self.default_password)
        self.user.save()
        self.valid_user_data = user_factories.UserFactory.build(
            email="testvalidserializer@serializer.com", is_verified=True
        )
        self.valid_user_data = model_to_dict(self.valid_user_data)
        self.not_verified_user = user_factories.UserFactory.create(
            is_verified=False,
            lockout_until=None,
            login_attempts=0,
        )

        self.request_factory = APIRequestFactory()
        self.request = Request(self.request_factory.post("/"))
        self.request.user = self.user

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
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.get_user_by_email",
                    return_value=self.user,
                )
            )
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
                    "email": self.user.email,
                    "password": self.default_password,
                }
            )
            assert serializer.is_valid(), serializer.errors
            assert serializer.validated_data["access"] == "access_token"
            assert serializer.validated_data["refresh"] == "refresh_token"

    def test_login_serializer_user_not_found(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.get_user_by_email", return_value=None)
            )

            serializer = user_serializers.UserLoginSerializer(
                data={"email": self.not_registered_user, "password": self.default_password}
            )

            with pytest.raises(PermissionDenied) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.INVALID_CREDENTIALS_MESSAGE

    def test_login_serializer_inactive_user(self):
        self.user.status = "inactive"
        self.user.save()

        with ExitStack() as stack:
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.get_user_by_email",
                    return_value=self.user,
                )
            )
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.check_lockout", return_value=None)
            )

            serializer = user_serializers.UserLoginSerializer(
                data={
                    "email": self.user.email,
                    "password": self.default_password,
                }
            )
            with pytest.raises(custom_exceptions.InactiveUserException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.INACTIVE_USER_MESSAGE

    def test_login_serializer_unverified_user(self):
        self.not_verified_user.set_password(self.default_password)
        self.not_verified_user.save()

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
                    "password": self.default_password,
                }
            )

            with pytest.raises(custom_exceptions.NotVerifiedUserException) as exc:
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

    def test_request_otp_valid_user(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.check_user_exists",
                    return_value=self.user,
                )
            )
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.get_user_by_email",
                    return_value=self.user,
                )
            )
            stack.enter_context(
                patch("users.helpers.otp_manager.OTPManager.set_otp", return_value=123456)
            )
            stack.enter_context(patch("users.helpers.otp_manager.OTPManager.send_otp"))

            serializer = user_serializers.RequestOTPSerializer(data={"email": self.user.email})
            assert serializer.is_valid(), serializer.errors
            assert serializer.save() == response_messages.OTP_SENT_MESSAGE

    def test_request_otp_server_exception(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.check_user_exists",
                    return_value=self.user,
                )
            )
            stack.enter_context(
                patch(
                    "users.api.persistence.UserPersistence.get_user_by_email",
                    return_value=self.user,
                )
            )
            stack.enter_context(
                patch(
                    "users.helpers.otp_manager.OTPManager.set_otp",
                    side_effect=ValueError("Error occurred on the server"),
                )
            )
            stack.enter_context(patch("users.helpers.otp_manager.OTPManager.send_otp"))

            serializer = user_serializers.RequestOTPSerializer(data={"email": self.user.email})
            assert serializer.is_valid()

            with pytest.raises(custom_exceptions.ServerException) as exc:
                serializer.save()

            assert "occurred on the server" in str(exc.value.detail)

    def test_request_otp_invalid_user(self):
        fake_email = "nonexistent@example.com"

        with ExitStack() as stack:
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.check_user_exists", return_value=None)
            )

            serializer = user_serializers.RequestOTPSerializer(data={"email": fake_email})

            with pytest.raises(custom_exceptions.UserNotFoundException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.USER_NOT_FOUND_MESSAGE

    def test_request_otp_invalid_email(self):
        fake_email = "nonexistent"

        with ExitStack() as stack:
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.check_user_exists", return_value=None)
            )

            serializer = user_serializers.RequestOTPSerializer(data={"email": fake_email})

            with pytest.raises(ValidationError):
                serializer.is_valid(raise_exception=True)

    def test_verify_email_valid(self):
        self.user.is_verified = False
        self.user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):
            serializer = user_serializers.VerifyEmailSerializer(
                data={"email": self.user.email, "otp": 123456}
            )
            assert serializer.is_valid(), serializer.errors
            serializer.save()
            assert self.user.is_verified

    def test_verify_email_invalid(self):
        fake_email = "fakemail@user.test"
        with (
            patch("users.api.persistence.UserPersistence.get_user_by_email", return_value=None),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):

            serializer = user_serializers.VerifyEmailSerializer(
                data={"email": fake_email, "otp": 123456}
            )

            with pytest.raises(custom_exceptions.UserNotFoundException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.USER_NOT_FOUND_MESSAGE

    def test_verify_email_invalid_otp(self):

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=False),
        ):

            serializer = user_serializers.VerifyEmailSerializer(
                data={"email": self.user.email, "otp": 654321}
            )

            with pytest.raises(custom_exceptions.InvalidOTPException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.INVALID_OTP_MESSAGE

    def test_verify_email_already_verified(self):

        self.user.is_verified = True
        self.user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):

            serializer = user_serializers.VerifyEmailSerializer(
                data={"email": self.user.email, "otp": 123456}
            )

            with pytest.raises(PermissionDenied) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.ALREADY_VERIFIED_USER_MESSAGE

    def test_forget_password_valid_user(self):
        self.user.is_verified = True
        self.user.set_password(self.default_password)
        self.user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):

            serializer = user_serializers.ForgetPasswordSerializer(
                data={"email": self.user.email, "otp": 123456, "password": "New@1234"}
            )
            assert serializer.is_valid(), serializer.errors
            assert serializer.save() is None

    def test_forget_password_valid_user_invalid_otp(self):

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=False),
        ):

            serializer = user_serializers.ForgetPasswordSerializer(
                data={"email": self.user.email, "otp": 123456, "password": "New@1234"}
            )

            with pytest.raises(custom_exceptions.InvalidOTPException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.INVALID_OTP_MESSAGE

    def test_forget_password_valid_user_same_password(self):

        self.user.set_password(self.default_password)
        self.user.save()

        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email", return_value=self.user
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):

            serializer = user_serializers.ForgetPasswordSerializer(
                data={"email": self.user.email, "otp": 123456, "password": self.default_password}
            )
            with pytest.raises(custom_exceptions.SamePasswordException) as exc:
                serializer.is_valid(raise_exception=True)
            assert str(exc.value.detail) == response_messages.SAME_PASSWORD_MESSAGE

    def test_forget_password_invalid_user(self):
        fake_email = "noexiststhisuser@user.test"
        with (
            patch("users.api.persistence.UserPersistence.get_user_by_email", return_value=None),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):

            serializer = user_serializers.ForgetPasswordSerializer(
                data={"email": fake_email, "otp": 123456, "password": "New@1234"}
            )

            with pytest.raises(custom_exceptions.UserNotFoundException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == response_messages.USER_NOT_FOUND_MESSAGE

    def test_change_password_success(self):
        new_password = "New@1234"
        self.user.set_password(self.default_password)
        self.user.save()

        serializer = user_serializers.ChangePasswordSerializer(
            data={"old_password": self.default_password, "new_password": new_password},
            context={"request": self.request},
        )
        assert serializer.is_valid(), serializer.errors
        serializer.save()
        self.user.refresh_from_db()
        assert self.user.check_password(new_password)

    def test_change_password_same_as_old(self):
        new_password = self.default_password

        serializer = user_serializers.ChangePasswordSerializer(
            data={"old_password": new_password, "new_password": new_password},
            context={"request": self.request},
        )
        with pytest.raises(custom_exceptions.SamePasswordException):
            serializer.is_valid(raise_exception=True)

    def test_change_password_incorrect_old(self):

        new_password = "NewPassword456"

        serializer = user_serializers.ChangePasswordSerializer(
            data={"old_password": "WrongPassword123", "new_password": new_password},
            context={"request": self.request},
        )
        with pytest.raises(custom_exceptions.InvalidCredentialsException):
            serializer.is_valid(raise_exception=True)

    def test_change_password_invalid_format(self):

        new_password = "short"

        serializer = user_serializers.ChangePasswordSerializer(
            data={"old_password": self.default_password, "new_password": new_password},
            context={"request": self.request},
        )
        assert not serializer.is_valid()
        assert "new_password" in serializer.errors
