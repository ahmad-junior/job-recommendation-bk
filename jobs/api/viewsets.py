from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

import common.permissions as common_permissions
import jobs.api.serializers as job_serializers
import jobs.models as job_models
import smart_engine.engine as recommender_engine


class BaseJobViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet for all job-related models.

    Features:
    - JWT-based authentication.
    - Only access to authenticated users.
    - Enables search, ordering, and filtering support.
    - Sets default ordering by `-created_at`.

    Methods:
    - get_serializer_context: Adds `request` to serializer context.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    ordering = ["-created_at"]
    search_fields: list[str] = []

    def get_serializer_context(self):
        """
        Adds request context to the serializer.

        Returns:
        - dict: Context dictionary.
        """
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


@extend_schema(
    tags=["Jobs"],
    summary="Job Listings, Management & Recommendations",
)
class JobViewSet(BaseJobViewSet):
    """
    Unified Job ViewSet

    Supports:
    - Job CRUD operations
    - Search, filtering, ordering
    - Personalized job recommendations (ML-based)
    """

    serializer_class = job_serializers.JobSerializer
    search_fields: list[str] = ["title", "offering_company", "location", "job_type"]
    ordering_fields: list[str] = ["created_at", "salary_min", "salary_max", "title"]
    filterset_fields = ["is_active"]
    permission_classes = [common_permissions.IsAdminOrEmployerOrReadOnly]

    def get_queryset(self):
        """
        Role-based queryset filtering.
        """
        user = self.request.user

        if user.is_admin:
            return job_models.Job.objects.all()

        if user.is_employer:
            return job_models.Job.objects.filter(admin=user)

        return job_models.Job.objects.all()

    # ✅ ML RECOMMENDATIONS ENDPOINT
    @extend_schema(
        summary="Get Personalized Job Recommendations",
        description="""
        Returns ML-based job recommendations using:
        - Content-based filtering
        - Collaborative filtering
        """,
        tags=["Jobs"],
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="recommendations",
        permission_classes=[IsAuthenticated],
    )
    def recommendations(self, request):
        engine = recommender_engine.RecommendationEngine()
        jobs = engine.recommend_jobs(
            user=request.user,
            limit=10,
        )

        page = self.paginate_queryset(jobs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)


@extend_schema(
    tags=["Jobs Application"],
    summary="Job Application Endpoints",
    description="""
    Manage job applications submitted by users.

    - Allows creation and management of job applications.
    - Supports filtering by applicant, job, and status.
    - Only authenticated users may apply.
    """,
    parameters=[
        OpenApiParameter(
            name="search",
            description="Search by job title or applicant email",
            required=False,
            type=str,
        ),
        OpenApiParameter(
            name="ordering", description="Order by created_at or status", required=False, type=str
        ),
    ],
)
class JobApplicationViewSet(BaseJobViewSet):
    """
    ViewSet for handling job applications.

    - Admins can filter by job ID using query param (?job=1).
    - Regular users can only see their own applications.
    """

    queryset = job_models.JobApplication.objects.all()
    serializer_class = job_serializers.JobApplicationSerializer
    search_fields: list[str] = ["job__title", "applicant__id", "status"]
    filterset_fields = ["status"]
    ordering_fields: list[str] = ["created_at", "status"]

    def get_queryset(self):
        user = self.request.user

        if user.is_employer or user.is_admin:
            job_id = self.request.query_params.get("job")
            if job_id:
                return job_models.JobApplication.objects.filter(job_id=job_id)
            return job_models.JobApplication.objects.all()

        return job_models.JobApplication.objects.filter(applicant=user)


@extend_schema(
    tags=["Bookmark Management"],
    summary="Bookmark Management for Jobs",
    description="""
    Manage jobs bookmarked by users.

    - Users can bookmark jobs for later.
    - Supports filtering and searching.
    - Only authenticated users may create bookmarks.
    """,
    parameters=[
        OpenApiParameter(
            name="search", description="Search by job title or company", required=False, type=str
        ),
        OpenApiParameter(
            name="ordering", description="Order by created_at", required=False, type=str
        ),
    ],
)
class BookmarkedJobViewSet(BaseJobViewSet):
    """
    ViewSet for handling bookmarked jobs.

    Allowed Methods:
    - GET: List and retrieve bookmarked jobs
    - POST: Bookmark a new job
    - DELETE: Remove a bookmarked job

    Disallowed Methods:
    - PUT, PATCH: Not supported for bookmarked jobs
    """

    http_method_names = ["get", "post", "delete"]

    permission_classes = [common_permissions.IsSelfAndJobSeekerOnly]
    serializer_class = job_serializers.BookmarkedJobSerializer
    search_fields: list[str] = ["user__email", "job__title", "job__offering_company"]
    ordering_fields: list[str] = ["created_at"]

    def get_queryset(self):
        """
        Return only the bookmarked jobs of the authenticated user.
        """
        return job_models.BookmarkedJob.objects.filter(user=self.request.user)
