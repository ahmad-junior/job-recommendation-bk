import secrets
from datetime import timedelta

from django.core.cache import cache

import common.exceptions as custom_exceptions
import constants.response_messages as response_messages
import users.helpers.email_alerts as email_alerts
from users import models as user_models


class OTPManager:
    def __init__(
        self,
        expiry_seconds: int = 300,
        max_requests: int = 5,
        block_time: int = 600,
        max_attempts: int = 3,
        temp_block_time: int = 120,
    ):
        """
        Initialize the OTPManager.

        Args:
            expiry_seconds (int): OTP expiration time in seconds (default: 300 seconds).
            max_requests (int): Maximum OTP requests allowed within the block time.
            block_time (int): Time (in seconds) to block further OTP requests if max requests exceed.
            max_attempts (int): Maximum incorrect OTP attempts before temporary block (default: 3).
            temp_block_time (int): Time (in seconds) for temporary block after too many incorrect attempts (default: 120 seconds).
        """
        self.expiry_seconds = expiry_seconds
        self.max_requests = max_requests
        self.block_time = block_time
        self.max_attempts = max_attempts
        self.temp_block_time = temp_block_time

    def send_otp(self, otp: int, user: user_models.User) -> None:
        """
        Send OTP to user registered email.

        Args:
            otp (int): OTP of the user.
            user (user_models.User): User Model.

        Returns:
            None
        """

        email_alerts.send_otp_email(user=user, otp=str(otp))

    def generate_otp(self) -> int:
        """
        Generate a random six-digit OTP.

        Returns:
            int: A secure six-digit OTP.
        """
        return secrets.SystemRandom().randrange(100000, 999999)

    def _format_time(self, seconds: int) -> str:
        """
        Convert seconds into hh:mm:ss format.

        Args:
            seconds (int): Time in seconds.

        Returns:
            str: Formatted time in hh:mm:ss.
        """
        time_delta = timedelta(seconds=seconds)
        return str(time_delta)

    def set_otp(self, user_identifier: str) -> int:
        """
        Generate and store an OTP in the cache, ensuring rate limits.

        Args:
            user_identifier (str): Unique identifier (e.g., phone number, email, user ID).

        Returns:
            int: The generated OTP.

        Raises:
            ValueError: If OTP request limit is exceeded.
        """
        request_count_key = f"otp_requests:{user_identifier}"
        block_key = f"otp_block:{user_identifier}"
        otp_key = f"otp:{user_identifier}"

        if cache.get(otp_key):
            formatted_time = self._format_time(cache.ttl(otp_key) or self.expiry_seconds)  # type: ignore[attr-defined]
            raise ValueError(response_messages.otp_already_exists_message(formatted_time))

        block_time_remaining = cache.ttl(block_key)  # type: ignore[attr-defined]
        if block_time_remaining and block_time_remaining > 0:
            formatted_time = self._format_time(block_time_remaining)
            raise ValueError(response_messages.too_many_otp_requests_message(formatted_time))

        request_count = cache.get(request_count_key, 0)
        if request_count >= self.max_requests:
            cache.set(block_key, 1, self.block_time)
            formatted_time = self._format_time(self.block_time)
            raise ValueError(response_messages.too_many_otp_requests_message(formatted_time))

        otp: int = self.generate_otp()
        cache.set(otp_key, otp, self.expiry_seconds)
        cache.set(request_count_key, request_count + 1, self.block_time)

        return otp

    def block_user(self, user_identifier: str, block_time: int | None = None) -> None:
        """
        Block user for a specific time.

        Args:
            user_identifier (str): Unique identifier.
            block_time (int, optional): Time in seconds to block the user. Defaults to self.temp_block_time.
        """
        block_time = block_time or self.temp_block_time
        block_key = f"otp_block:{user_identifier}"
        attempts_key = f"otp_attempts:{user_identifier}"

        cache.set(block_key, 1, block_time)
        cache.set(attempts_key, 0)

        raise custom_exceptions.ForbiddenActionException(
            detail=response_messages.too_many_otp_requests_message(self._format_time(block_time))
        )

    def verify_otp(self, user_identifier: str, otp: int) -> bool | int:
        """
        Verify if the provided OTP is correct, otherwise track failed attempts and possibly block the user.

        Args:
            user_identifier (str): Unique identifier.
            otp (int): The OTP entered by the user.

        Returns:
            bool or int: True if OTP is valid, otherwise remaining attempts.
        """
        block_key = f"otp_block:{user_identifier}"
        attempts_key = f"otp_attempts:{user_identifier}"
        otp_key = f"otp:{user_identifier}"

        block_time_remaining = cache.ttl(block_key)  # type: ignore[attr-defined]
        if block_time_remaining and block_time_remaining > 0:
            formatted_time = self._format_time(block_time_remaining)
            raise custom_exceptions.ForbiddenActionException(
                detail=response_messages.too_many_otp_requests_message(formatted_time)
            )

        stored_otp = cache.get(otp_key)
        if stored_otp and int(stored_otp) == otp:
            cache.delete(otp_key)
            cache.delete(attempts_key)
            return True

        unverified_attempts = cache.get(attempts_key, 0) + 1
        cache.set(attempts_key, unverified_attempts, self.block_time)

        if unverified_attempts >= self.max_attempts:
            self.block_user(user_identifier=user_identifier, block_time=self.temp_block_time)

        return False
