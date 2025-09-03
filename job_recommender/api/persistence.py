from django.utils import timezone

import job_recommender.api.serializers as job_recommender_serializers
import jobs.models as job_models
import users.models as user_models


class Features:
    """
    A utility class for extracting structured features from users and jobs
    to support the job recommendation engine.

    This class centralizes the feature extraction process for both
    content-based and collaborative filtering techniques, ensuring
    consistency in how user profiles, job data, and interactions
    are represented.
    """

    @staticmethod
    def load_user_features(user: user_models.User) -> dict:
        """
        Prepare structured user profile data for recommendation models.

        Parameters
        ----------
        user : user_models.User
            The user instance whose features are to be extracted.

        Returns
        -------
        dict
            A dictionary containing:
                - "skills" (list[str]): Names of the user's skills.
                - "education" (list[str]): Degrees obtained by the user.
                - "experience_years" (int): Total years of professional experience.
        """
        serialized = job_recommender_serializers.UserFeatureSerializer(user).data

        skills = [s["name"] for s in serialized["skills"]]
        education = [e["degree"] for e in serialized["educations"]]

        experience_months = 0
        for exp in serialized["experiences"]:
            end_date = exp["end_date"] or timezone.now().date()
            start_date = exp["start_date"]
            months = (end_date - start_date).days // 30
            experience_months += months

        return {
            "skills": skills,
            "education": education,
            "experience_years": experience_months // 12,
        }

    @staticmethod
    def load_active_jobs() -> list:
        """
        Retrieve all active job postings.

        Returns
        -------
        list
            A list of active Job model instances that can be used
            as candidate recommendations.
        """
        jobs = job_models.Job.objects.filter(is_active=True)
        return list(jobs)

    @staticmethod
    def load_user_bookmarked_job_ids(user: user_models.User) -> set:
        """
        Get the IDs of jobs that the user has bookmarked.

        These serve as implicit feedback signals for collaborative
        filtering approaches.

        Parameters
        ----------
        user : user_models.User
            The user instance whose bookmarked jobs are being queried.

        Returns
        -------
        set
            A set of job IDs bookmarked by the given user.
        """
        return set(
            job_models.BookmarkedJob.objects.filter(user=user).values_list("job_id", flat=True)
        )
