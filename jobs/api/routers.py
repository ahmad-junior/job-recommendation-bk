from rest_framework.routers import DefaultRouter

import jobs.api.viewsets as job_viewsets

router = DefaultRouter()

router.register(r"jobs", job_viewsets.JobViewSet, basename="job")
router.register(r"applications", job_viewsets.JobApplicationViewSet, basename="job-application")
router.register(r"bookmarks", job_viewsets.BookmarkedJobViewSet, basename="bookmarked-job")

urlpatterns = router.urls
