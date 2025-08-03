from typing import Optional

from django.http import HttpRequest, HttpResponse

import constants.helpers as const_helpers


class HelperMethods:
    @staticmethod
    def get_client_ip(request: HttpRequest) -> Optional[str]:
        """
        Get client IP address from request headers.
        """
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return request.META.get("REMOTE_ADDR")

    @staticmethod
    def get_request_body(request: HttpRequest) -> Optional[str] | None:
        """
        Decode request body if method is in CONST_WARN_REQUEST_METHODS.
        """

        if request.method in const_helpers.CONST_WARN_REQUEST_METHODS:
            try:
                return request.body.decode("utf-8")
            except Exception:
                return None
        return None

    @staticmethod
    def get_response_body(response: HttpResponse, max_length: int = 10000) -> Optional[str] | None:
        """
        Decode response content with specified length.
        """
        try:
            return response.content.decode("utf-8")[:max_length]
        except Exception:
            return None
