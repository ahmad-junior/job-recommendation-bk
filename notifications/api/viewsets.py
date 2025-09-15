from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

import common.permissions as common_permissions
import notifications.api.serializers as notification_serializers
import notifications.models as notification_models


@extend_schema(
    tags=["Notifications"],
    summary="User Notifications",
    description="""
    Manage user notifications.

    - **Allowed Methods**: `GET`, `PUT`, `PATCH`, `DELETE`
    - **Not Allowed**: `POST` (notifications are system-generated)
    - **Permissions**: Only the authenticated user can access their own notifications.
    - **Authentication**: JWT required.
    """,
    parameters=[
        OpenApiParameter(
            name="search",
            description="Search by notification title or message",
            required=False,
            type=str,
        ),
        OpenApiParameter(
            name="ordering",
            description="Order by created_at or is_read",
            required=False,
            type=str,
        ),
    ],
)
class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for handling user notifications.

    Features:
    - Users can view, update, and delete only **their own notifications**.
    - Notifications cannot be created via this endpoint (system-only).
    - Supports search, filtering, and ordering.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, common_permissions.IsSelfNotificationOnly]

    serializer_class = notification_serializers.NotificationSerializer
    http_method_names = ["get", "put", "patch", "delete"]

    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ["is_read"]
    search_fields: list[str] = ["title", "message"]
    ordering_fields: list[str] = ["created_at", "is_read"]
    ordering = ["-created_at"]

    def get_queryset(self):
        """
        Restrict notifications to the authenticated user only.
        """
        return notification_models.Notification.objects.filter(user=self.request.user)
