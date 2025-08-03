import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
class TestLogRoutes:
    @pytest.fixture
    def client(self):
        return APIClient()

    def test_get_logs_route_exists(self, client):
        url = reverse("request-log-list")
        response = client.get(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND
