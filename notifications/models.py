from django.conf import settings
from django.db import models

import common.models as common_models
import constants.choices as custom_choices


class Notification(common_models.BaseModel):
    """
    Basic Notification model for Job Recommendation System.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
        help_text="Target user for this notification. Null means system-wide.",
    )  # type: ignore

    title = models.CharField(max_length=255, help_text="Short title of the notification.")  # type: ignore

    message = models.TextField(help_text="Detailed content of the notification.")  # type: ignore

    type = models.CharField(
        max_length=50,
        choices=custom_choices.NOTIFICATION_TYPE_CHOICES,
        default=custom_choices.NOTIFICATION_TYPE_CHOICES[0][0],
        help_text="Category/type of the notification.",
    )  # type: ignore

    is_read = models.BooleanField(default=False)  # type: ignore

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def __str__(self):
        if self.user:
            return f"Notification for {self.user.username}: {self.title}"
        return f"System Notification: {self.title}"
