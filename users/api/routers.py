from django.urls import path
from rest_framework_simplejwt import views as jwt_views

from users.api import viewsets as user_viewsets

urlpatterns = [
    # JWT Token Views
    path(
        "user/auth/token/obtain/",
        jwt_views.TokenObtainPairView.as_view(),
        name="token_create",
    ),
    path(
        "user/auth/token/refresh/",
        jwt_views.TokenRefreshView.as_view(),
        name="token_refresh",
    ),
    path(
        "user/auth/token/verify/",
        jwt_views.TokenVerifyView.as_view(),
        name="token_verify",
    ),
    # Custom Users Auth
    path("user/auth/register/", user_viewsets.AuthUserRegistrationView.as_view(), name="register"),
    path("user/auth/login/", user_viewsets.AuthUserLoginView.as_view(), name="login"),
    path("user/auth/request-otp/", user_viewsets.RequestOTPView.as_view(), name="request-otp"),
    path(
        "user/auth/verify-email/",
        user_viewsets.VerifyEmailView.as_view(),
        name="verify-email",
    ),
    path(
        "user/auth/forget-password/",
        user_viewsets.ForgetPasswordView.as_view(),
        name="forget-password",
    ),
    path(
        "user/auth/change-password/",
        user_viewsets.ChangePasswordView.as_view(),
        name="change-password",
    ),
    path(
        "user/auth/logout/",
        user_viewsets.AuthUserLogoutView.as_view(),
        name="logout",
    ),
]
