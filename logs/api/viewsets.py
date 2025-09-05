from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, permissions
from rest_framework_simplejwt.authentication import JWTAuthentication

import common.permissions as common_permissions
import logs.api.filters as log_filters
import logs.api.persistence as log_persistence
import logs.models as log_models
from logs.api.serializers import RequestLogSerializer


@extend_schema(
    tags=["Logs"],
    summary="List API Request Logs",
    description="""
    Retrieve a paginated, searchable, and filterable list of API request logs.

    - Requires authentication.
    - Searchable by path, method, and user email.
    - Supports filtering by method, status code, and date range.
    - Can be ordered by creation time, user, method, path, and status code.
    """,
    responses={200: RequestLogSerializer(many=True)},
)
class RequestLogListAPIView(generics.ListAPIView):
    """
    get:
    Returns a list of API request logs with support for filtering, searching, and ordering.

    Only authenticated users can access this endpoint.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RequestLogSerializer
    permission_classes = [common_permissions.IsAdminReadOnly]

    queryset = log_models.RequestLog.objects.all().select_related("user")
    serializer_class = RequestLogSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = log_filters.RequestLogFilter
    ordering_fields = ["created_at", "user", "method", "path", "response_status_code"]
    ordering = ["-created_at"]
    search_fields = ["path", "method", "user__email"]

    def get_queryset(self):
        """
        Override default to fetch logs using the persistence layer.
        """
        return log_persistence.LogPersistence.get_logs()
