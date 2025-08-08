import json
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
    def get_request_body(request: HttpRequest, max_length: int = 10000) -> Optional[str]:
        """
        Safely decode the request body if method is in CONST_WARN_REQUEST_METHODS.
        Uses a stored copy (_body_copy) if available.
        Truncates to `max_length` characters.
        """
        if request.method not in const_helpers.CONST_WARN_REQUEST_METHODS:
            return ""

        try:
            raw_body = getattr(request, "_body_copy", None)

            if raw_body is None:
                return ""

            if request.content_type and "application/json" in request.content_type:
                body = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else str(raw_body)
            elif request.POST:
                body = json.dumps(dict(request.POST))
            else:
                body = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else str(raw_body)

            return body[:max_length]
        except Exception:
            return "Could not read request body"

    @staticmethod
    def get_response_body(response: HttpResponse, max_length: int = 10000) -> Optional[str] | None:
        """
        Decode response content with specified length.
        """
        try:
            return response.content.decode("utf-8")[:max_length]
        except Exception:
            return None
