from django.urls import path

from users.api import viewsets as user_viewsets

urlpatterns = [
    # JWT Token Views
    path(
        "user/auth/token/obtain/",
        user_viewsets.CustomTokenObtainPairView.as_view(),
        name="token_create",
    ),
    path(
        "user/auth/token/refresh/",
        user_viewsets.CustomTokenRefreshView.as_view(),
        name="token_refresh",
    ),
    path(
        "user/auth/token/verify/",
        user_viewsets.CustomTokenVerifyView.as_view(),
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
    path(
        "user/me/",
        user_viewsets.UserDetailsView.as_view(),
        name="user-details",
    ),
]
