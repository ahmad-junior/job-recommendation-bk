import pytest
from rest_framework import status

import common.exceptions as custom_exceptions


@pytest.mark.django_db
class TestCustomExceptions:

    def test_server_exception(self):
        try:
            raise custom_exceptions.ServerException()
        except custom_exceptions.ServerException as e:
            assert e.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
            assert e.default_detail == custom_exceptions.ServerException.default_detail
            assert e.default_code == "server_error"

    def test_user_found_exception(self):
        try:
            raise custom_exceptions.UserFoundException()
        except custom_exceptions.UserFoundException as e:
            assert e.status_code == status.HTTP_409_CONFLICT
            assert e.default_detail == custom_exceptions.UserFoundException.default_detail
            assert e.default_code == "user_found"

    def test_invalid_credentials_exception(self):
        try:
            raise custom_exceptions.InvalidCredentialsException()
        except custom_exceptions.InvalidCredentialsException as e:
            assert e.status_code == status.HTTP_401_UNAUTHORIZED
            assert e.default_detail == custom_exceptions.InvalidCredentialsException.default_detail
            assert e.default_code == "invalid_credentials"

    def test_user_not_found_exception(self):
        try:
            raise custom_exceptions.UserNotFoundException()
        except custom_exceptions.UserNotFoundException as e:
            assert e.status_code == status.HTTP_404_NOT_FOUND
            assert e.default_detail == custom_exceptions.UserNotFoundException.default_detail
            assert e.default_code == "user_not_found"

    def test_forbidden_action_exception(self):
        try:
            raise custom_exceptions.ForbiddenActionException()
        except custom_exceptions.ForbiddenActionException as e:
            assert e.status_code == status.HTTP_403_FORBIDDEN
            assert e.default_detail == custom_exceptions.ForbiddenActionException.default_detail
            assert e.default_code == "forbidden_action"

    def test_invalid_otp_exception(self):
        try:
            raise custom_exceptions.InvalidOTPException()
        except custom_exceptions.InvalidOTPException as e:
            assert e.status_code == status.HTTP_400_BAD_REQUEST
            assert e.default_detail == custom_exceptions.InvalidOTPException.default_detail
            assert e.default_code == "invalid_otp"

    def test_same_password_exception(self):
        try:
            raise custom_exceptions.SamePasswordException()
        except custom_exceptions.SamePasswordException as e:
            assert e.status_code == status.HTTP_400_BAD_REQUEST
            assert e.default_detail == custom_exceptions.SamePasswordException.default_detail
            assert e.default_code == "same_password"

    def test_not_verified_user_exception(self):
        try:
            raise custom_exceptions.NotVerifiedUserException()
        except custom_exceptions.NotVerifiedUserException as e:
            assert e.status_code == status.HTTP_409_CONFLICT
            assert e.default_detail == custom_exceptions.NotVerifiedUserException.default_detail
            assert e.default_code == "not_verified"

    def test_inactive_user_exception(self):
        try:
            raise custom_exceptions.InactiveUserException()
        except custom_exceptions.InactiveUserException as e:
            assert e.status_code == status.HTTP_403_FORBIDDEN
            assert e.default_detail == custom_exceptions.InactiveUserException.default_detail
            assert e.default_code == "inactive_user"
