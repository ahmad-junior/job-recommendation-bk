from rest_framework import serializers

import logs.models as log_models
import users.api.serializers as user_serializers


class RequestLogSerializer(serializers.ModelSerializer):

    user_details = user_serializers.UserBriefSerializer(source="user", read_only=True)

    class Meta:
        model = log_models.RequestLog
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at", "user_details"]
