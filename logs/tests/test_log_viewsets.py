import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from users.tests import factories as user_factories


@pytest.mark.django_db
class TestLogViewsets:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.client = APIClient()
        self.user = user_factories.UserFactory.create(
            is_verified=True,
            lockout_until=None,
            status="active",
            is_admin=True,
        )
        self.client.force_authenticate(user=self.user)
        self.routes = {
            "request_logs": reverse("request-log-list"),
        }

    def test_request_logs_list(self):
        response = self.client.get(self.routes["request_logs"])

        assert response.status_code == status.HTTP_200_OK
