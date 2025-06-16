from rest_framework import status
from rest_framework.exceptions import APIException

import constants.response_messages as response_messages


class ServerException(APIException):
    """
    Exception for when an unexpected error occurs on the server.

    :param: status_code: 500
    :param: default_detail: 'An unexpected error occurred on the server. Please try again.'
    :param: default_code: 'server_error'
    """

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "An unexpected error occurred on the server. Please try again."
    default_code = "server_error"


class UserFoundException(APIException):
    """
    Exception raised when a user is already found based on the provided email.

    :param status_code: 409
    :param default_detail: response_messages.USER_EXISTS_MESSAGE
    :param default_code: 'user_found'
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = response_messages.USER_EXISTS_MESSAGE
    default_code = "user_found"


class InvalidCredentialsException(APIException):
    """
    Exception raised when the provided credentials are invalid.

    :param status_code: 401
    :param default_detail: response_messages.INVALID_CREDENTIALS_MESSAGE
    :param default_code: 'invalid_credentials'
    """

    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = response_messages.INVALID_CREDENTIALS_MESSAGE
    default_code = "invalid_credentials"


class ForbiddenActionException(APIException):
    """
    Exception raised when a user tries to perform an action that is forbidden.

    :param status_code: 403
    :param default_detail: response_messages.FORBIDDEN_MESSAGE
    :param default_code: 'forbidden_action'
    """

    status_code = status.HTTP_403_FORBIDDEN
    default_detail = response_messages.FORBIDDEN_MESSAGE
    default_code = "forbidden_action"


class UserNotFoundException(APIException):
    """
    Exception raised when a user is not found based on the provided email.

    :param status_code: 404
    :param default_detail: response_messages.USER_NOT_FOUND_MESSAGE
    :param default_code: 'user_not_found'
    """

    status_code = status.HTTP_404_NOT_FOUND
    default_detail = response_messages.USER_NOT_FOUND_MESSAGE
    default_code = "user_not_found"


class InvalidOTPException(APIException):
    """
    Exception raised when an OTP is invalid or expired.

    :param status_code: 400
    :param default_detail: response_messages.INVALID_OTP_MESSAGE
    :param default_code: 'invalid_otp'
    """

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = response_messages.INVALID_OTP_MESSAGE
    default_code = "invalid_otp"


class SamePasswordException(APIException):
    """
    Exception raised when the user tries to reset the password to the same password.

    :param status_code: 400
    :param default_detail: response_messages.SAME_PASSWORD_MESSAGE
    :param default_code: 'same_password'
    """

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = response_messages.SAME_PASSWORD_MESSAGE
    default_code = "same_password"


class NotVerifiedUserException(APIException):
    """
    Exception raised when a user attempts an action that requires email verification
    but the account is not yet verified.

    :param status_code: 409
    :param default_detail: response_messages.UNVERIFIED_USER_MESSAGE
    :param default_code: 'not_verified'
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = response_messages.UNVERIFIED_USER_MESSAGE
    default_code = "not_verified"


class InactiveUserException(APIException):
    """
    Exception raised when an inactive user attempts to authenticate or access protected resources.

    :param status_code: 403
    :param default_detail: response_messages.INACTIVE_USER_MESSAGE
    :param default_code: 'inactive_user'
    """

    status_code = status.HTTP_403_FORBIDDEN
    default_detail = response_messages.INACTIVE_USER_MESSAGE
    default_code = "inactive_user"
