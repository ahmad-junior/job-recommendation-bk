from jobs.api.routers import urlpatterns as jobs_urlpatterns
from logs.api.routers import urlpatterns as logs_urlpatterns
from notifications.api.routers import urlpatterns as notifications_urlpatterns
from stats.api.routers import urlpatterns as stats_urlpatterns
from users.api.routers import urlpatterns as users_urlpatterns

router_urlpatterns = []

router_urlpatterns += users_urlpatterns
router_urlpatterns += logs_urlpatterns
router_urlpatterns += jobs_urlpatterns
router_urlpatterns += stats_urlpatterns
router_urlpatterns += notifications_urlpatterns
