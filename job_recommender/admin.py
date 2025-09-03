from django.contrib import admin

import job_recommender.models as recommender_models

admin.site.register(recommender_models.JobRecommendationLog)
