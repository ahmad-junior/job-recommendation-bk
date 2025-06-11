from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied

import constants.response_messages as response_messages
import users.api.persistence as user_persistence
from JRS import settings as app_settings
from users.tests import factories as user_factories


@pytest.mark.django_db
class TestUserPersistence:

    @pytest.fixture(autouse=True)
    def setup(self):

        self.validated_data = {
            "email": "muhammadahmadkon@gmail.com",
            "first_name": "Muhammad",
            "last_name": "Ahmad",
            "password": "TestPass123!",
            "gender": "male",
        }

        self.user = user_factories.UserFactory.create()
        self.invalid_email = "nonexistent@example.com"

    def test_get_user_by_email_success(self):
        found_user = user_persistence.UserPersistence.get_user_by_email(self.user.email)
        assert found_user == self.user

    def test_get_user_by_email_failure(self):
        assert user_persistence.UserPersistence.get_user_by_email(self.invalid_email) is None

    def test_create_user(self):
        user = user_persistence.UserPersistence.create_user(self.validated_data)

        assert user.email == self.validated_data["email"]
        assert user.first_name == self.validated_data["first_name"]
        assert user.last_name == self.validated_data["last_name"]
        assert user.gender == self.validated_data["gender"]

    def test_update_user_login_time(self):
        user_persistence.UserPersistence.update_user_login_time(self.user)
        assert self.user.login_attempts == 0
        assert self.user.last_login_time is not None

    def test_handle_failed_login_attempt_below_threshold(self, monkeypatch):
        monkeypatch.setattr(app_settings, "MAX_LOGIN_ATTEMPTS", 5)
        monkeypatch.setattr(app_settings, "LOCKOUT_TIME", 15)

        self.user.login_attempts = 2
        with pytest.raises(AuthenticationFailed):
            user_persistence.UserPersistence.handle_failed_login_attempt(self.user)

        assert self.user.login_attempts == 3

    def test_handle_failed_login_attempt_above_threshold(self, monkeypatch):

        monkeypatch.setattr(app_settings, "MAX_LOGIN_ATTEMPTS", 5)
        monkeypatch.setattr(app_settings, "LOCKOUT_TIME", 15)

        self.user.login_attempts = app_settings.MAX_LOGIN_ATTEMPTS + 1
        with pytest.raises(PermissionDenied) as exc:
            user_persistence.UserPersistence.handle_failed_login_attempt(self.user)

        assert str(exc.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE

    def test_check_lockout_unlocks_user(self):
        self.user.lockout_until = timezone.now() - timedelta(minutes=5)
        self.user.login_attempts = 0
        self.user.save()

        user_persistence.UserPersistence.check_lockout(self.user)
        self.user.refresh_from_db()

        assert self.user.lockout_until is None
        assert self.user.login_attempts == 0

    def test_check_lockout_denied(self):
        self.user.lockout_until = timezone.now() + timedelta(minutes=5)
        self.user.save()

        with pytest.raises(PermissionDenied) as exc:
            user_persistence.UserPersistence.check_lockout(self.user)
        assert str(exc.value.detail) == response_messages.ACCOUNT_LOCKED_MESSAGE

    def test_generate_tokens(self):
        data = user_persistence.UserPersistence.generate_tokens(self.user)
        assert "access" in data
        assert "refresh" in data
        assert data["id"] == self.user.pk
        assert data["name"] == self.user.name
