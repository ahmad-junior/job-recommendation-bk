from django.urls import path

from logs.api import viewsets as logs_viewsets

urlpatterns = [
    path("logs/", logs_viewsets.RequestLogListAPIView.as_view(), name="request-log-list"),
]
