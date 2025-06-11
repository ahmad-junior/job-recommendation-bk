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
        self.user_verified = user_factories.UserFactory.create(is_verified=True, lockout_until=None)
        self.routes = {
            "register": reverse("register"),
            "login": reverse("login"),
            # "request_otp": reverse("request-otp"),
            # "forget_password": reverse("forget-password"),
            # "verify_email": reverse("verify-email"),
            # "update_profile": reverse("profile-update"),
        }
        self.default_password = "Valid@1234"

    def test_register_user(self):

        response = self.client.post(self.routes["register"], data=self.payload, format="json")

        assert response.status_code == 201

    def test_login_user(self):
        self.user_verified.set_password(self.default_password)
        self.user_verified.save()
        payload = {"email": self.user_verified.email, "password": self.default_password}
        response = self.client.post(self.routes["login"], data=payload, format="json")

        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data
