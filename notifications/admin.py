from django.contrib import admin

import notifications.models as notification_models

admin.site.register(notification_models.Notification)
