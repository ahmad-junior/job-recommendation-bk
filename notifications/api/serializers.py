from rest_framework import serializers

import notifications.models as notification_models


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer for Notification model.
    - Create: requires title, message, type, and optionally user.
    - Update: only allows is_read field.
    """

    class Meta:
        model = notification_models.Notification
        fields = ["id", "user", "title", "message", "type", "is_read", "created_at"]
        read_only_fields = ["id", "created_at"]

    def update(self, instance, validated_data):
        is_read = validated_data.get("is_read", instance.is_read)
        instance.is_read = is_read
        instance.save(update_fields=["is_read"])
        return instance

    def validate(self, attrs):
        """
        Custom validation:
        - On creation: title and message are required.
        - On update: only is_read is validated.
        """
        if self.instance is None:
            if not attrs.get("title"):
                raise serializers.ValidationError({"title": "Title is required."})
            if not attrs.get("message"):
                raise serializers.ValidationError({"message": "Message is required."})
            if not attrs.get("type"):
                raise serializers.ValidationError({"type": "Notification type is required."})
        return attrs
