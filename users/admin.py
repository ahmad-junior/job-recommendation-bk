from django.contrib import admin

import users.models as user_models

admin.site.register(user_models.User)
admin.site.register(user_models.Skill)
admin.site.register(user_models.Education)
admin.site.register(user_models.Experience)
admin.site.register(user_models.Language)
admin.site.register(user_models.Profile)
