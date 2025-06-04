from datetime import timedelta

import pytest
from django.utils import timezone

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

    def test_check_user_exists_true(self):
        assert user_persistence.UserPersistence.check_user_exists(self.user.email) is True

    def test_check_user_exists_false(self):
        assert user_persistence.UserPersistence.check_user_exists(self.invalid_email) is False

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

    def test_increment_failed_login_attempt(self):
        initial_attempts = self.user.login_attempts
        user_persistence.UserPersistence.increment_failed_login_attempt(self.user)
        assert self.user.login_attempts == initial_attempts + 1

    def test_is_locked_false(self):
        self.user.lockout_until = timezone.now() - timedelta(minutes=1)
        self.user.login_attempts = 0
        assert user_persistence.UserPersistence.is_locked(self.user) is False

    def test_is_locked_true(self):
        self.user.lockout_until = timezone.now() + timedelta(minutes=5)
        self.user.login_attempts = app_settings.MAX_LOGIN_ATTEMPTS
        assert user_persistence.UserPersistence.is_locked(self.user) is True
