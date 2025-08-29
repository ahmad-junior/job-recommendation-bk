from unittest.mock import patch

import pytest
from django.forms.models import model_to_dict
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

import constants.response_messages as response_messages
from users.tests import factories as user_factories


@pytest.mark.django_db
class TestUserViewsets:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.payload = user_factories.UserFactory.build()
        self.payload = model_to_dict(self.payload)
        self.client = APIClient()
        self.user_verified = user_factories.UserFactory.create(
            is_verified=True, lockout_until=None, status="active"
        )
        self.user_unverified = user_factories.UserFactory.create(
            is_verified=False, lockout_until=None
        )
        self.client.force_authenticate(user=self.user_verified)
        self.routes = {
            "register": reverse("register"),
            "login": reverse("login"),
            "request_otp": reverse("request-otp"),
            "verify_email": reverse("verify-email"),
            "forget_password": reverse("forget-password"),
            "change_password": reverse("change-password"),
            "logout": reverse("logout"),
            "user_details": reverse("user-details"),
        }
        self.default_password = "Valid@1234"

    def test_register_user(self):

        response = self.client.post(self.routes["register"], data=self.payload, format="json")

        assert response.status_code == 201

    def test_login_user(self):
        self.user_verified.set_password(self.default_password)
        self.user_verified.save()
        payload = {"email": self.user_verified.email, "password": self.default_password}
        response = self.client.post(self.routes["login"], data=payload, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert "name" in response.data
        assert "id" in response.data
        assert "isEmployer" in response.data
        assert "isJobSeeker" in response.data

    def test_logout_user(self):
        response = self.client.post(self.routes["logout"], format="json")
        assert response.status_code == status.HTTP_200_OK
        assert response.data == response_messages.USER_LOGOUT_MESSAGE

    def test_request_otp(self):
        with (
            patch(
                "users.api.persistence.UserPersistence.check_user_exists",
                return_value=self.user_unverified,
            ),
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.user_unverified,
            ),
            patch("users.helpers.otp_manager.OTPManager.set_otp", return_value=123456),
            patch("users.helpers.otp_manager.OTPManager.send_otp"),
        ):
            response = self.client.post(
                self.routes["request_otp"],
                data={"email": self.user_unverified.email},
                format="json",
            )

            assert response.status_code == status.HTTP_200_OK
            assert response.data == response_messages.OTP_SENT_MESSAGE

    def test_verify_email(self):
        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.user_unverified,
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):
            response = self.client.put(
                self.routes["verify_email"],
                data={"email": self.user_unverified.email, "otp": 123456},
                format="json",
            )
            self.user_unverified.refresh_from_db()

            assert response.status_code == status.HTTP_200_OK
            assert response.data == response_messages.EMAIL_VERIFY_SUCCESS_MESSAGE
            assert self.user_unverified.is_verified

    def test_forget_password(self):
        new_password = "New@1234"
        with (
            patch(
                "users.api.persistence.UserPersistence.get_user_by_email",
                return_value=self.user_verified,
            ),
            patch("users.helpers.otp_manager.OTPManager.verify_otp", return_value=True),
        ):
            payload = {
                "email": self.user_verified.email,
                "otp": 123456,
                "password": new_password,
            }
            response = self.client.put(self.routes["forget_password"], data=payload, format="json")
            self.user_verified.refresh_from_db()

            assert response.status_code == status.HTTP_200_OK
            assert response.data == response_messages.FORGOT_PASSWORD_SUCCESS_MESSAGE

    def test_change_password(self):
        new_password = "New@1234"
        self.user_verified.set_password(self.default_password)
        self.user_verified.save()

        payload = {
            "old_password": self.default_password,
            "new_password": new_password,
        }
        response = self.client.put(self.routes["change_password"], data=payload, format="json")
        self.user_verified.refresh_from_db()

        assert response.status_code == status.HTTP_200_OK
        assert response.data == response_messages.PASSWORD_CHANGE_SUCCESS_MESSAGE

    def test_user_details(self):
        response = self.client.get(self.routes["user_details"])

        assert response.status_code == status.HTTP_200_OK
