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
    :param default_detail: constants.USER_NOT_FOUND_MESSAGE
    :param default_code: 'user_found'
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = response_messages.USER_EXISTS_MESSAGE
    default_code = "user_found"
