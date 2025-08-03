from rest_framework import serializers

import logs.models as log_models


class RequestLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = log_models.RequestLog
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]
