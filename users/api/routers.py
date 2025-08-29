from django.urls import include, path
from rest_framework.routers import DefaultRouter

from users.api import viewsets as user_viewsets

router = DefaultRouter()
router.register(r"user-users", user_viewsets.UserViewSet, basename="user-users")
router.register(r"user-skills", user_viewsets.SkillViewSet, basename="user-skills")
router.register(r"user-educations", user_viewsets.EducationViewSet, basename="user-educations")
router.register(r"user-experiences", user_viewsets.ExperienceViewSet, basename="user-experiences")
router.register(r"user-languages", user_viewsets.LanguageViewSet, basename="user-languages")
router.register(r"user-profiles", user_viewsets.ProfileViewSet, basename="user-profiles")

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
    path("", include(router.urls)),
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
