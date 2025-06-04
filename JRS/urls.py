"""
URL configuration for certificate issuer project.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from constants.environment_choices import EnvironmentChoices
from JRS.router_urls import router_urlpatterns


def trigger_error(request):  # "pragma: no cover"
    """
    Raise a deliberate ValueError for testing purposes.
    This function is intended to trigger a ValueError with a specific message to simulate an error scenario.
    It is commonly used for testing error handling and logging mechanisms.
    Args:
        request: The request object (not used in this function, but included for context).
    Raises:
        ValueError: This exception is deliberately raised to test error handling and reporting mechanisms.
    Notes:
        This function should only be used in development or testing environments.
        Ensure that error handling and logging are properly configured to handle and report this exception.
    """
    raise ValueError("[SENTRY] -- This is a deliberate error for testing purposes")


urlpatterns = [
    path("api/", include(router_urlpatterns)),
    path("api/job-recommendation-system/admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path("api/users/sentry-debug/", trigger_error),
]

# Restrict access to schema according to Environment
if settings.ENVIRONMENT in [
    EnvironmentChoices.LOCAL.value,
    EnvironmentChoices.DEVELOPMENT.value,
]:  # "pragma: no cover"
    urlpatterns += [
        path("api/job-recommendation-system/schema/", SpectacularAPIView.as_view(), name="schema"),
        path(
            "api/job-recommendation-system/schema/swagger-ui/",
            SpectacularSwaggerView.as_view(url_name="schema"),
            name="swagger-ui",
        ),
        path(
            "api/job-recommendation-system/schema/redoc/",
            SpectacularRedocView.as_view(url_name="schema"),
            name="redoc",
        ),
    ]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
