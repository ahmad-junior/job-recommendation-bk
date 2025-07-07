from django.contrib import admin

import jobs.models as job_models

admin.site.register(job_models.Job)
admin.site.register(job_models.JobApplication)
admin.site.register(job_models.BookmarkedJob)
