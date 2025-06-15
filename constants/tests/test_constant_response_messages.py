import pytest

import constants.response_messages as response_messages


@pytest.mark.django_db
class TestConstantResponseMessages:

    @pytest.fixture(autouse=True)
    def setup(self):

        self.remaining_time = 120
        self.expected_otp_exists_message = (
            f"OTP already exists. Please wait, try again in {self.remaining_time}"
        )
        self.too_many_otp_requests_message = (
            f"Too many OTP requests. Try again in {self.remaining_time}."
        )

    def test_otp_already_exists_message(self):
        result = response_messages.otp_already_exists_message(self.remaining_time)
        assert result == self.expected_otp_exists_message

    def test_too_many_otp_requests_message(self):
        result = response_messages.too_many_otp_requests_message(self.remaining_time)
        assert result == self.too_many_otp_requests_message
