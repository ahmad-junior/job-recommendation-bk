from typing import Any, Dict, Optional

from django.db.models import QuerySet

import logs.api.serializers as log_serializers
import logs.models as log_models


class LogPersistence:
    @staticmethod
    def create_log(data: Dict[str, Any]) -> Optional[log_models.RequestLog]:
        """
        Create a request log using validated serializer data.
        """
        serializer = log_serializers.RequestLogSerializer(data=data)
        if serializer.is_valid():
            return serializer.save()
        return None

    @staticmethod
    def get_logs() -> QuerySet[log_models.RequestLog]:
        """
        Fetch recent logs for admin/debugging.
        """
        return log_models.RequestLog.objects.all().order_by("-created_at")
