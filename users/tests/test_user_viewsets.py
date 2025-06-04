import pytest
from django.forms.models import model_to_dict
from django.urls import reverse
from rest_framework.test import APIClient

from users.tests import factories as user_factories


@pytest.mark.django_db
class TestUserViewsets:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.payload = user_factories.UserFactory.build()
        self.payload = model_to_dict(self.payload)
        self.client = APIClient()
        self.routes = {
            "register": reverse("register"),
            # "login": reverse("login"),
            # "request_otp": reverse("request-otp"),
            # "forget_password": reverse("forget-password"),
            # "verify_email": reverse("verify-email"),
            # "update_profile": reverse("profile-update"),
        }

    def test_register_user(self):

        response = self.client.post(self.routes["register"], data=self.payload, format="json")

        assert response.status_code == 201
