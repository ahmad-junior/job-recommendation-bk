from django.urls import path

import stats.api.viewsets as stat_viewsets

urlpatterns = [
    path("stats/", stat_viewsets.DashboardStatsAPIView.as_view(), name="dashboard-stats"),
]
