from django.db import models

import common.models as common_models
import jobs.models as job_models
from JRS import settings


class JobRecommendationLog(common_models.BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # type: ignore
    job = models.ForeignKey(job_models.Job, on_delete=models.CASCADE)  # type: ignore
    score = models.FloatField()  # type: ignore
    explanation = models.JSONField()  # type: ignore

    def __str__(self):
        return f"Recommendation for {self.user} - Job: {self.job} (Score: {self.score})"

    class Meta:
        unique_together = ("user", "job")
        verbose_name = "Job Recommendation Log"
        verbose_name_plural = "Job Recommendation Logs"
