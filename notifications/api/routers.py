from rest_framework.routers import DefaultRouter

import notifications.api.viewsets as notification_viewsets

router = DefaultRouter()

router.register(
    r"notifications", notification_viewsets.NotificationViewSet, basename="notification"
)

urlpatterns = router.urls
