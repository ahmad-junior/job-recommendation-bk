import os

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt import views as jwt_views
from rest_framework_simplejwt.authentication import JWTAuthentication

import common.permissions as common_permissions
import constants.notification_messages as notification_messages
import constants.response_messages as response_messages
import notifications.api.persistence as notification_persistence
import users.models as user_models
from users.api import serializers as user_serializers


@extend_schema(tags=["Users"])
class AuthUserRegistrationView(APIView):
    """
    API view for registering a new user.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = (permissions.AllowAny,)
    serializer_class = user_serializers.RegisterSerializer

    def post(self, request) -> Response:
        """
        Register a user and return user data without OTP.

        Args:
        - request (Request): The HTTP POST request containing user registration data.

        Returns:
        - Response: JSON response with user details.
        """
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = self.perform_create(serializer)

        return Response(
            {
                "message": response_messages.USER_REGISTERED_MESSAGE,
                "user": {
                    "id": user.pk,
                    "email": user.email,
                    "name": user.name,
                },
            },
            status=status.HTTP_201_CREATED,
        )

    def perform_create(self, serializer: user_serializers.RegisterSerializer) -> user_models.User:
        """
        Create a new user based on the serializer data.

        Args:
        - serializer (RegisterSerializer): The serializer instance containing user data.

        Returns:
        - user: The created user object.
        """
        return serializer.save(request=self.request)


@extend_schema(tags=["Users"])
class AuthUserLoginView(APIView):
    """
    API view for log in user.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = (permissions.AllowAny,)
    serializer_class = user_serializers.UserLoginSerializer

    def post(self, request) -> Response:
        """
        Authenticate and log in user.

        This method authenticates and logs in a user based on username and password.

        Args:
        - request (Request): The HTTP POST request containing user authentication data.

        Returns:
        - Response: JSON response indicating the success of user authentication and login.
        """
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        validated_data = serializer.validated_data

        access_token = validated_data.get("access")
        refresh_token = validated_data.get("refresh")

        response_data = {
            "id": validated_data.get("id"),
            "name": validated_data.get("name"),
            "isEmployer": validated_data.get("isEmployer", False),
            "isJobSeeker": validated_data.get("isJobSeeker", False),
            "isAdmin": validated_data.get("isAdmin", False),
        }

        response = Response(response_data, status=status.HTTP_200_OK)

        response.set_cookie(
            key=os.environ.get("ACCESS_TOKEN_COOKIE_NAME", "access_token"),
            value=access_token,
            httponly=os.environ.get("IS_HTTP_ONLY_COOKIES", True),
            secure=os.environ.get("IS_SECURE_COOKIES", True),
            samesite=os.environ.get("SAME_SITE_COOKIES", "None"),
            max_age=int(os.environ.get("ACCESS_TOKEN_COOKIE_AGE", 86400)),
        )
        response.set_cookie(
            key=os.environ.get("REFRESH_TOKEN_COOKIE_NAME", "refresh_token"),
            value=refresh_token,
            httponly=os.environ.get("IS_HTTP_ONLY_COOKIES", True),
            secure=os.environ.get("IS_SECURE_COOKIES", True),
            samesite=os.environ.get("SAME_SITE_COOKIES", "None"),
            max_age=int(os.environ.get("REFRESH_TOKEN_COOKIE_AGE", 604800)),
        )

        return response


@extend_schema(tags=["Users"])
class AuthUserLogoutView(APIView):
    """
    API view for logging out the user.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = (permissions.IsAuthenticated, common_permissions.IsSelfOnly)

    def post(self, request) -> Response:
        """
        Log out the user by deleting the access and refresh tokens.

        Args:
        - request (Request): The HTTP POST request to log out the user.

        Returns:
        - Response: JSON response confirming the logout.
        """
        response = Response(response_messages.USER_LOGOUT_MESSAGE, status=status.HTTP_200_OK)
        response.delete_cookie(
            key=os.environ.get("ACCESS_TOKEN_COOKIE_NAME", "access_token"),
            samesite=os.environ.get("SAME_SITE_COOKIES", "None"),
        )
        response.delete_cookie(
            key=os.environ.get("REFRESH_TOKEN_COOKIE_NAME", "refresh_token"),
            samesite=os.environ.get("SAME_SITE_COOKIES", "None"),
        )

        notification_persistence.NotificationPersistence.create_notification(
            {"user": request.user.id, **notification_messages.NOTIFICATION_MESSAGES["LOGOUT"]}
        )

        return response


@extend_schema(tags=["Users"])
class RequestOTPView(APIView):
    """
    API view for requesting OTP based on the user's email.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = (permissions.AllowAny,)
    serializer_class = user_serializers.RequestOTPSerializer

    def post(self, request):
        """
        Generate and send OTP to the user based on email.

        Args:
            request (Request): The HTTP POST request containing the user's email.

        Returns:
            Response: JSON response with OTP status.
        """
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        otp_response = serializer.save(request=self.request)

        return Response(otp_response, status=status.HTTP_200_OK)


@extend_schema(tags=["Users"])
class VerifyEmailView(APIView):
    """
    API view for verify user email.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.AllowAny]
    serializer_class = user_serializers.VerifyEmailSerializer

    def put(self, request):
        """
        Verify Email if the OTP is correct.

        Args:
            request (Request): The HTTP POST request containing email, and OTP.

        Returns:
            Response: JSON response confirming the email is verified.
        """
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(response_messages.EMAIL_VERIFY_SUCCESS_MESSAGE, status=status.HTTP_200_OK)


@extend_schema(tags=["Users"])
class ForgetPasswordView(APIView):
    """
    API view for resetting forgotten passwords.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.AllowAny]
    serializer_class = user_serializers.ForgetPasswordSerializer

    def put(self, request):
        """
        Reset password if the OTP is correct.

        Args:
            request (Request): The HTTP POST request containing email, OTP, and new password.

        Returns:
            Response: JSON response confirming the password reset.
        """
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            response_messages.FORGOT_PASSWORD_SUCCESS_MESSAGE, status=status.HTTP_200_OK
        )


@extend_schema(tags=["Users"])
class ChangePasswordView(APIView):
    """
    API view for changing the user's password.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = user_serializers.ChangePasswordSerializer
    permission_classes = [common_permissions.IsSelfOnly]

    def put(self, request):
        """
        Change the user's password.

        Args:
            request (Request): The HTTP PUT request containing the old and new passwords.

        Returns:
            Response: JSON response confirming the password change.
        """
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        notification_persistence.NotificationPersistence.create_notification(
            {
                "user": request.user.id,
                **notification_messages.NOTIFICATION_MESSAGES["PASSWORD_CHANGED"],
            }
        )

        return Response(
            response_messages.PASSWORD_CHANGE_SUCCESS_MESSAGE, status=status.HTTP_200_OK
        )


@extend_schema(tags=["Users"])
class CustomTokenObtainPairView(jwt_views.TokenObtainPairView):
    pass


@extend_schema(tags=["Users"])
class CustomTokenRefreshView(jwt_views.TokenRefreshView):
    pass


@extend_schema(tags=["Users"])
class CustomTokenVerifyView(jwt_views.TokenVerifyView):
    pass


@extend_schema(tags=["Users"])
class UserDetailsView(APIView):
    """
    API view for user details.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated, common_permissions.IsSelfOnly]

    def get(self, request):
        """
        Retrieve user details.

        Args:
            request (Request): The HTTP GET request to retrieve user details.

        Returns:
            Response: JSON response with user details.
        """
        user = request.user

        user = user_models.User.objects.filter(id=user.id).first()
        if not user or not user.status == "active":
            return Response(
                {"detail": f"User account is {user.status}"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user_data = {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "isEmployer": user.is_employer,
            "isJobSeeker": user.is_job_seeker,
            "isAdmin": user.is_admin,
        }

        return Response(user_data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["User Management"],
    summary="Admin & Self access to user data",
    description="""
    Allows admin users to manage all users in the system.

    - Full CRUD access for admin users only.
    - Cannot be accessed by regular users.
    """,
    parameters=[
        OpenApiParameter(name="search", description="Search by email or name", type=str),
        OpenApiParameter(name="ordering", description="Order by created_at", type=str),
    ],
)
class UserViewSet(viewsets.ModelViewSet):
    """
    Admin ViewSet for managing users.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated, common_permissions.IsSelfOrAdmin]
    serializer_class = user_serializers.UserSerializer

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["email", "first_name", "last_name", "contact_number", "status"]
    filterset_fields = ["is_admin", "is_job_seeker", "is_employer", "is_verified"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return user_models.User.objects.all()
        return user_models.User.objects.filter(id=user.id)


@extend_schema(
    tags=["User Skill Management"],
    summary="Manage your skills",
    description="Authenticated users can list, create, and delete their skills.",
)
class SkillViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user skills.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = user_serializers.SkillSerializer

    def get_queryset(self):
        return user_models.Skill.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(
    tags=["User Education Management"],
    summary="Manage your education history",
    description="Authenticated users can manage their education records.",
)
class EducationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user education.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = user_serializers.EducationSerializer

    def get_queryset(self):
        return user_models.Education.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(
    tags=["User Experience Management"],
    summary="Manage your job experiences",
    description="Authenticated users can manage their job experience records.",
)
class ExperienceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user job experiences.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = user_serializers.ExperienceSerializer

    def get_queryset(self):
        return user_models.Experience.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(
    tags=["User Language Management"],
    summary="Manage languages you speak",
    description="Authenticated users can list and update their language proficiencies.",
)
class LanguageViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing languages spoken by the user.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = user_serializers.LanguageSerializer

    def get_queryset(self):
        return user_models.Language.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(
    tags=["User Profile Management"],
    summary="Manage your personal profile",
    description="Create or update your resume, portfolio links, and social URLs.",
)
class ProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user profile.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = user_serializers.ProfileSerializer

    def get_queryset(self):
        return user_models.Profile.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
