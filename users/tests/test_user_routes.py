import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
class TestUserRoutes:
    @pytest.fixture
    def client(self):
        return APIClient()

    def test_token_create_route_exists(self, client):
        url = reverse("token_create")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_token_refresh_route_exists(self, client):
        url = reverse("token_refresh")
        response = client.post(url, {"refresh": "dummy"})
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_token_verify_route_exists(self, client):
        url = reverse("token_verify")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_register_route_exists(self, client):
        url = reverse("register")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_login_route_exists(self, client):
        url = reverse("login")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_request_otp_route_exists(self, client):
        url = reverse("request-otp")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_forget_password_route_exists(self, client):
        url = reverse("forget-password")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_verify_email_route_exists(self, client):
        url = reverse("verify-email")
        response = client.put(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_change_password_route_exists(self, client):
        url = reverse("change-password")
        response = client.put(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_logout_route_exists(self, client):
        url = reverse("logout")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND

    def test_user_details_route_exists(self, client):
        url = reverse("user-details")
        response = client.post(url, {}, format="json")
        assert response.status_code != status.HTTP_404_NOT_FOUND
