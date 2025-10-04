from datetime import timedelta

from django.utils.timezone import now
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

import common.permissions as common_permissions
import jobs.models as job_models
import users.models as user_models


class DashboardStatsAPIView(APIView):
    """
    API endpoint that provides statistical data for the admin dashboard.
    """

    permission_classes = [common_permissions.IsAdminReadOnly]

    @extend_schema(
        tags=["Dashboard Stats"],
        summary="Get Dashboard Admin Statistics",
        description="""
        This endpoint returns aggregated statistics for the admin dashboard,
        including both **card-level stats** (totals as of today) and **graph stats**
        (trend data across the last 21 days).

        params:
            days: (int) Number of days.

        ### Card Stats:
        - `total_users`: Total number of registered users
        - `verified_users`: Number of verified users
        - `jobs_posted`: Total jobs posted
        - `active_jobs`: Total active jobs
        - `applications`: Total applications submitted

        ### Graph Stats:
        A time series dataset for the past 21 days, each entry containing:
        - `date`: ISO format date (YYYY-MM-DD)
        - `users`: Total users count on that date
        - `verified_users`: Verified users count
        - `jobs_posted`: Jobs posted count
        - `active_jobs`: Active jobs count
        - `applications`: Applications submitted count
        """,
        responses={
            200: OpenApiResponse(
                response={
                    "type": "object",
                    "properties": {
                        "card_stats": {
                            "type": "object",
                            "properties": {
                                "total_users": {"type": "integer", "example": 2000},
                                "verified_users": {"type": "integer", "example": 1600},
                                "jobs_posted": {"type": "integer", "example": 400},
                                "active_jobs": {"type": "integer", "example": 330},
                                "applications": {"type": "integer", "example": 1380},
                            },
                        },
                        "graph_stats": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "date": {
                                        "type": "string",
                                        "format": "date",
                                        "example": "2025-07-22",
                                    },
                                    "users": {"type": "integer", "example": 2000},
                                    "verified_users": {"type": "integer", "example": 1600},
                                    "jobs_posted": {"type": "integer", "example": 400},
                                    "active_jobs": {"type": "integer", "example": 330},
                                    "applications": {"type": "integer", "example": 1380},
                                },
                            },
                        },
                    },
                },
                description="Successfully retrieved dashboard statistics",
                examples=[
                    OpenApiExample(
                        "Sample Response",
                        value={
                            "card_stats": {
                                "total_users": 2000,
                                "verified_users": 1600,
                                "jobs_posted": 400,
                                "active_jobs": 330,
                                "applications": 1380,
                            },
                            "graph_stats": [
                                {
                                    "date": "2025-07-01",
                                    "users": 1200,
                                    "verified_users": 1000,
                                    "jobs_posted": 300,
                                    "active_jobs": 250,
                                    "applications": 900,
                                },
                                {
                                    "date": "2025-07-22",
                                    "users": 2000,
                                    "verified_users": 1600,
                                    "jobs_posted": 400,
                                    "active_jobs": 330,
                                    "applications": 1380,
                                },
                            ],
                        },
                    )
                ],
            ),
            400: OpenApiResponse(description="Bad Request - Invalid parameters"),
            401: OpenApiResponse(description="Unauthorized - Authentication required"),
            403: OpenApiResponse(
                description="Forbidden - You do not have permission to access this resource"
            ),
        },
    )
    def get(self, request):
        today = now().date()

        try:
            request_days = int(request.query_params.get("days", 7))
        except ValueError:
            request_days = 7

        request_days = max(7, min(request_days, 90))

        start_date = today - timedelta(days=request_days - 1)
        prev_start_date = start_date - timedelta(days=request_days)
        prev_end_date = start_date - timedelta(days=1)

        total_users = user_models.User.objects.count()
        current_users = user_models.User.objects.filter(date_joined__date__gte=start_date).count()
        prev_users = user_models.User.objects.filter(
            date_joined__date__gte=prev_start_date,
            date_joined__date__lte=prev_end_date,
        ).count()
        users_change = current_users - prev_users
        users_percent = (users_change / prev_users * 100) if prev_users else 0
        users_type = "up" if users_change >= 0 else "down"

        verified_users = user_models.User.objects.filter(is_verified=True).count()
        current_verified = user_models.User.objects.filter(
            is_verified=True, date_joined__date__gte=start_date
        ).count()
        prev_verified = user_models.User.objects.filter(
            is_verified=True,
            date_joined__date__gte=prev_start_date,
            date_joined__date__lte=prev_end_date,
        ).count()
        verified_change = current_verified - prev_verified
        verified_percent = (verified_change / prev_verified * 100) if prev_verified else 0
        verified_type = "up" if verified_change >= 0 else "down"

        total_jobs = job_models.Job.objects.count()
        current_jobs = job_models.Job.objects.filter(created_at__date__gte=start_date).count()
        prev_jobs = job_models.Job.objects.filter(
            created_at__date__gte=prev_start_date, created_at__date__lte=prev_end_date
        ).count()
        jobs_change = current_jobs - prev_jobs
        jobs_percent = (jobs_change / prev_jobs * 100) if prev_jobs else 0
        jobs_type = "up" if jobs_change >= 0 else "down"

        active_jobs = job_models.Job.objects.filter(is_active=True).count()
        current_active_jobs = job_models.Job.objects.filter(
            is_active=True, created_at__date__gte=start_date
        ).count()
        prev_active_jobs = job_models.Job.objects.filter(
            is_active=True,
            created_at__date__gte=prev_start_date,
            created_at__date__lte=prev_end_date,
        ).count()
        active_jobs_change = current_active_jobs - prev_active_jobs
        active_jobs_percent = (
            (active_jobs_change / prev_active_jobs * 100) if prev_active_jobs else 0
        )
        active_jobs_type = "up" if active_jobs_change >= 0 else "down"

        total_applications = job_models.JobApplication.objects.count()
        current_applications = job_models.JobApplication.objects.filter(
            created_at__date__gte=start_date
        ).count()
        prev_applications = job_models.JobApplication.objects.filter(
            created_at__date__gte=prev_start_date, created_at__date__lte=prev_end_date
        ).count()
        applications_change = current_applications - prev_applications
        applications_percent = (
            (applications_change / prev_applications * 100) if prev_applications else 0
        )
        applications_type = "up" if applications_change >= 0 else "down"

        card_stats = {
            "total_users": {
                "value": total_users,
                "change": users_change,
                "percent": round(users_percent, 2),
                "type": users_type,
            },
            "verified_users": {
                "value": verified_users,
                "change": verified_change,
                "percent": round(verified_percent, 2),
                "type": verified_type,
            },
            "jobs_posted": {
                "value": total_jobs,
                "change": jobs_change,
                "percent": round(jobs_percent, 2),
                "type": jobs_type,
            },
            "active_jobs": {
                "value": active_jobs,
                "change": active_jobs_change,
                "percent": round(active_jobs_percent, 2),
                "type": active_jobs_type,
            },
            "applications": {
                "value": total_applications,
                "change": applications_change,
                "percent": round(applications_percent, 2),
                "type": applications_type,
            },
        }

        stats = []
        for i in range(request_days):
            day = start_date + timedelta(days=i)
            stats.append(
                {
                    "date": day,
                    "users": user_models.User.objects.filter(created_at__date=day).count(),
                    "verifiedUsers": user_models.User.objects.filter(
                        is_verified=True, created_at__date=day
                    ).count(),
                    "jobsPosted": job_models.Job.objects.filter(created_at__date=day).count(),
                    "activeJobs": job_models.Job.objects.filter(
                        is_active=True, created_at__date=day
                    ).count(),
                    "applications": job_models.JobApplication.objects.filter(
                        created_at__date=day
                    ).count(),
                }
            )

        return Response({"card_stats": card_stats, "graph_stats": stats})


class JobApplicationStatsAPIView(APIView):
    """
    API endpoint that provides application statistics grouped by status for a specific job.
    """

    permission_classes = [common_permissions.IsAdminReadOnly]

    @extend_schema(
        tags=["Dashboard Stats"],
        summary="Get Job Application Statistics",
        description="""
        Returns statistics for applications of a specific job, grouped by status.

        Query Params:
        - `job_id`: (int, required) ID of the job.

        ### Application Stats:
        - `total`: Total applications for the job
        - `viewed`: Applications marked as viewed
        - `rejected`: Applications rejected
        - `accepted`: Applications accepted
        """,
        responses={
            200: OpenApiResponse(
                response={
                    "type": "object",
                    "properties": {
                        "applications": {
                            "type": "object",
                            "properties": {
                                "total": {"type": "integer", "example": 50},
                                "viewed": {"type": "integer", "example": 20},
                                "rejected": {"type": "integer", "example": 15},
                                "accepted": {"type": "integer", "example": 10},
                            },
                        }
                    },
                },
                description="Successfully retrieved job application statistics",
                examples=[
                    OpenApiExample(
                        "Sample Response",
                        value={
                            "applications": {
                                "total": 50,
                                "viewed": 20,
                                "rejected": 15,
                                "accepted": 10,
                            }
                        },
                    )
                ],
            ),
            400: OpenApiResponse(description="Bad Request - Missing or invalid job_id"),
            401: OpenApiResponse(description="Unauthorized - Authentication required"),
            403: OpenApiResponse(description="Forbidden - You do not have permission"),
        },
    )
    def get(self, request):
        job_id = request.query_params.get("job_id")

        if not job_id:
            return Response(
                {"detail": "Missing required parameter: job_id"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            job = job_models.Job.objects.get(id=job_id)
        except job_models.Job.DoesNotExist:
            return Response(
                {"detail": f"Job with id {job_id} not found"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        total_applications = job_models.JobApplication.objects.filter(job=job).count()
        applied_count = job_models.JobApplication.objects.filter(job=job, status="applied").count()
        viewed_count = job_models.JobApplication.objects.filter(job=job, status="reviewed").count()
        rejected_count = job_models.JobApplication.objects.filter(
            job=job, status="rejected"
        ).count()
        accepted_count = job_models.JobApplication.objects.filter(
            job=job, status="accepted"
        ).count()

        application_stats = {
            "total": total_applications,
            "applied": applied_count,
            "viewed": viewed_count,
            "rejected": rejected_count,
            "accepted": accepted_count,
        }

        return Response({"applications": application_stats})
