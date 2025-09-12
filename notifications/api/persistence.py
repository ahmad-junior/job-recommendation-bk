import notifications.api.serializers as notification_serializers
import notifications.models as notification_models


class NotificationPersistence:
    """
    Persistence layer for Notification.
    Handles creation and controlled updates.
    """

    @staticmethod
    def create_notification(data: dict) -> notification_models.Notification:
        """
        Validates input data using serializer, then creates a Notification.
        Returns the created Notification instance.
        """
        serializer = notification_serializers.NotificationSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            return serializer.save()
