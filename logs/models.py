from django.db import models

import common.models as common_models
from JRS import settings


class RequestLog(common_models.BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="request_logs",
    )  # type: ignore
    ip_address = models.GenericIPAddressField(null=True, blank=True)  # type: ignore
    method = models.CharField(max_length=10)  # type: ignore
    path = models.TextField()  # type: ignore
    endpoint = models.CharField(max_length=512, blank=True)  # type: ignore
    query_params = models.JSONField(null=True, blank=True)  # type: ignore
    request_body = models.JSONField(null=True, blank=True)  # type: ignore
    response_status_code = models.PositiveSmallIntegerField()  # type: ignore
    response_body = models.JSONField(null=True, blank=True)  # type: ignore
    user_agent = models.TextField(blank=True)  # type: ignore
    referrer = models.TextField(blank=True)  # type: ignore
    is_authenticated = models.BooleanField(default=False)  # type: ignore
    timestamp = models.DateTimeField(auto_now_add=True)  # type: ignore
    duration_ms = models.PositiveIntegerField(null=True, blank=True)  # type: ignore

    class Meta:
        verbose_name = "Request Log"
        verbose_name_plural = "Request Logs"
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.method} {self.path} - {self.response_status_code}"
