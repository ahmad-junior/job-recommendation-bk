from django.db import models
from django.utils import timezone

import common.models as common_models
import constants.choices as custom_choices
from JRS import settings


class Notification(common_models.BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
        help_text="Target user for this notification. Null means it's a system-wide notification.",
    )  # type: ignore
    title = models.CharField(max_length=255)  # type: ignore
    message = models.TextField()  # type: ignore
    type = models.CharField(
        max_length=255,
        choices=custom_choices.NOTIFICATION_TYPE_CHOICES,
        default=custom_choices.APPLICATION_STATUS_CHOICES[0][0],
    )  # type: ignore
    action_link = models.URLField(
        max_length=1000,
        null=True,
        blank=True,
        help_text="Optional URL to direct the user for action",
    )  # type: ignore
    is_read = models.BooleanField(default=False)  # type: ignore
    is_active = models.BooleanField(default=True)  # type: ignore
    read_at = models.DateTimeField(null=True, blank=True)  # type: ignore

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])

    def __str__(self):
        if self.user:
            return f"Notification for {self.user.username}: {self.title}"
        return f"System Notification: {self.title}"
