from typing import List

from django.db.models import Count, Q

import jobs.models as job_models
import users.models as user_models
from smart_engine.persistence import Features


class RecommendationEngine:
    """
    Hybrid Job Recommendation Engine

    - Content-based filtering (skills)
    - Collaborative filtering (bookmarks)
    """

    @classmethod
    def recommend_jobs(
        cls,
        user: user_models.User,
        limit: int = 10,
    ) -> List[job_models.Job]:

        user_features = Features.load_user_features(user)
        bookmarked_job_ids = Features.load_user_bookmarked_job_ids(user)

        candidates = cls._generate_candidates(user_features)
        scored = cls._score_candidates(
            user,
            user_features,
            bookmarked_job_ids,
            candidates,
        )

        scored.sort(key=lambda x: x["score"], reverse=True)
        return [item["job"] for item in scored[:limit]]

    @staticmethod
    def _generate_candidates(
        user_features: dict,
        max_candidates: int = 500,
    ) -> List[job_models.Job]:
        """
        Reduce search space using DB-level filters.
        """

        skills = user_features.get("skills", [])

        if skills:
            q = Q()
            for skill in skills:
                q |= Q(required_skills__icontains=skill)

            jobs = (
                job_models.Job.objects.filter(is_active=True)
                .filter(q)
                .order_by("-created_at")[:max_candidates]
            )

            if jobs.exists():
                return list(jobs)

        # Cold start fallback
        # TODO: Add fallback flag, to tell user to complete his profile
        return list(
            job_models.Job.objects.filter(is_active=True).order_by("-created_at")[:max_candidates]
        )

    @classmethod
    def _score_candidates(
        cls,
        user: user_models.User,
        user_features: dict,
        bookmarked_job_ids: set,
        candidates: List[job_models.Job],
    ) -> List[dict]:

        collaborative_map = cls._collaborative_scores(user)
        scored = []

        for job in candidates:
            content = cls._content_similarity(user_features, job)
            collaborative = collaborative_map.get(job.pk, 0.0)

            score = (0.6 * content) + (0.4 * collaborative)

            if job.pk in bookmarked_job_ids:
                score *= 0.3  # avoid repetition

            scored.append({"job": job, "score": score})

        return scored

    @staticmethod
    def _content_similarity(user_features: dict, job: job_models.Job) -> float:
        """
        Skill overlap similarity.
        """

        user_skills = {s.lower() for s in user_features.get("skills", [])}

        if not job.required_skills or not user_skills:
            return 0.0

        job_skills = {s.strip().lower() for s in job.required_skills.split(",")}

        overlap = user_skills & job_skills
        return len(overlap) / len(user_skills)

    @staticmethod
    def _collaborative_scores(user: user_models.User) -> dict:
        """
        Implicit collaborative filtering using bookmarks.
        """

        user_bookmarks = job_models.BookmarkedJob.objects.filter(user=user).values_list(
            "job_id", flat=True
        )

        if not user_bookmarks:
            return {}

        similar_users = (
            job_models.BookmarkedJob.objects.filter(job_id__in=user_bookmarks)
            .exclude(user=user)
            .values_list("user_id", flat=True)
        )

        job_popularity = (
            job_models.BookmarkedJob.objects.filter(user_id__in=similar_users)
            .values("job_id")
            .annotate(count=Count("id"))
        )

        return {item["job_id"]: item["count"] / 10.0 for item in job_popularity}
