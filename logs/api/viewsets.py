from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics

import logs.api.filters as log_filters
import logs.api.persistence as log_persistence
import logs.models as log_models
from logs.api.serializers import RequestLogSerializer


class RequestLogListAPIView(generics.ListAPIView):
    queryset = log_models.RequestLog.objects.all().select_related("user")
    serializer_class = RequestLogSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = log_filters.RequestLogFilter
    ordering_fields = ["created_at", "user", "method", "path", "response_status_code"]
    ordering = ["-created_at"]
    search_fields = ["path", "method", "user__email"]

    def get_queryset(self):
        return log_persistence.LogPersistence.get_logs()
