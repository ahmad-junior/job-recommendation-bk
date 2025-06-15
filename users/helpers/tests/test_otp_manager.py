from unittest.mock import patch

import pytest
from django.core.cache import cache

import constants.response_messages as response_messages
import users.helpers.otp_manager as otp_manager
from common.exceptions import ForbiddenActionException
from users.tests import factories as user_factories


@pytest.mark.django_db
class TestOTPManager:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.user = user_factories.UserFactory.create()
        self.user_identifier = str(self.user.id)
        self.otp_manager = otp_manager.OTPManager()
        cache.clear()

    def test_generate_and_verify_otp_success(self):
        otp = self.otp_manager.set_otp(self.user_identifier)
        assert self.otp_manager.verify_otp(self.user_identifier, otp) is True

    def test_set_otp_twice_within_expiry_should_fail(self):
        self.otp_manager.set_otp(self.user_identifier)

        with pytest.raises(ValueError) as exc:
            self.otp_manager.set_otp(self.user_identifier)

        assert str(exc.value) == response_messages.otp_already_exists_message(
            self.otp_manager._format_time(self.otp_manager.expiry_seconds)
        )

    def test_exceeding_otp_request_limit_should_block_user(self):
        for _ in range(self.otp_manager.max_requests):
            cache.delete(f"otp:{self.user_identifier}")
            self.otp_manager.set_otp(self.user_identifier)

        cache.delete(f"otp:{self.user_identifier}")

        with pytest.raises(ValueError) as exc:
            self.otp_manager.set_otp(self.user_identifier)

        assert str(exc.value) == response_messages.too_many_otp_requests_message(
            self.otp_manager._format_time(self.otp_manager.block_time)
        )

    def test_verify_otp_with_incorrect_attempts_then_block(self):
        cache.delete(f"otp:{self.user_identifier}")
        self.otp_manager.set_otp(self.user_identifier)

        for i in range(self.otp_manager.max_attempts - 1):
            result = self.otp_manager.verify_otp(self.user_identifier, 123456)
            if i < self.otp_manager.max_attempts - 1:
                assert result is False

        with pytest.raises(ForbiddenActionException):
            self.otp_manager.verify_otp(self.user_identifier, 123456)

    def test_set_otp_when_block_key_exists_should_raise(self):
        block_key = f"otp_block:{self.user_identifier}"
        cache.set(block_key, 1, timeout=60)

        with pytest.raises(ValueError) as exc:
            self.otp_manager.set_otp(self.user_identifier)

        remaining = cache.ttl(block_key)
        assert str(exc.value) == response_messages.too_many_otp_requests_message(
            self.otp_manager._format_time(remaining)
        )

    def test_verify_after_manual_block_should_fail(self):
        cache.set(f"otp_block:{self.user_identifier}", 1, timeout=60)

        with pytest.raises(ForbiddenActionException):
            self.otp_manager.verify_otp(self.user_identifier, 123456)

    def test_block_user_sets_keys_correctly(self):
        with pytest.raises(ForbiddenActionException):
            self.otp_manager.block_user(self.user_identifier, block_time=15)

        assert cache.get(f"otp_block:{self.user_identifier}") == 1
        assert cache.get(f"otp_attempts:{self.user_identifier}") == 0

    def test_send_otp_calls_email_alerts(self):
        otp = 123456
        template = response_messages.OTP_TEMPLATE
        subject = response_messages.OTP_SUBJECT

        with patch("users.helpers.email_alerts.send_otp_email") as mock_send_email:
            self.otp_manager.send_otp(otp=otp, user=self.user, template=template, subject=subject)

            mock_send_email.assert_called_once_with(
                user=self.user, otp=str(otp), template=template, subject=subject
            )
