import time

from django.utils.deprecation import MiddlewareMixin

import common.helpers as helper_methods
import constants.helpers as const_helpers
import logs.api.persistence as log_persistence


class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request._start_time = time.time()

        if request.method in const_helpers.CONST_WARN_REQUEST_METHODS:
            try:
                request._body_copy = request.body
            except Exception:
                request._body_copy = None

    def process_response(self, request, response):

        if request.method in const_helpers.CONST_SAFE_REQUEST_METHODS:
            return response

        user = getattr(request, "user", None)
        if user and user.is_authenticated and (user.is_staff or user.is_superuser):
            return response

        should_log_sensitive_data = not any(
            request.path.startswith(p) for p in const_helpers.CONST_SENSITIVE_PATHS
        )

        duration = int((time.time() - getattr(request, "_start_time", time.time())) * 1000)

        try:
            data = {
                "user": user.id if user and user.is_authenticated else None,
                "ip_address": helper_methods.HelperMethods.get_client_ip(request),
                "method": request.method,
                "path": request.build_absolute_uri(),
                "endpoint": request.path,
                "query_params": dict(request.GET),
                "request_body": (
                    helper_methods.HelperMethods.get_request_body(request)
                    if should_log_sensitive_data
                    else "Sensitive data not logged"
                ),
                "response_status_code": response.status_code,
                "response_body": (
                    helper_methods.HelperMethods.get_response_body(response)
                    if should_log_sensitive_data
                    else "Sensitive data not logged"
                ),
                "user_agent": request.META.get("HTTP_USER_AGENT", ""),
                "referrer": request.META.get("HTTP_REFERER", ""),
                "is_authenticated": user.is_authenticated if user else False,
                "duration_ms": duration,
            }

            log_persistence.LogPersistence.create_log(data)
        except Exception:
            pass

        return response
