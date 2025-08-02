from django.contrib import admin

import logs.models as log_models

admin.site.register(log_models.RequestLog)
