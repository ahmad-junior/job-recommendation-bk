from django.db.models.signals import post_save
from django.dispatch import receiver

import constants.notification_messages as notification_messages
import notifications.api.persistence as notification_persistence
from JRS import settings

User = settings.AUTH_USER_MODEL


@receiver(post_save, sender=User)
def create_welcome_notification(sender, instance, created, **kwargs):
    if created:
        notification_persistence.NotificationPersistence.create_notification(
            {"user": instance.id, **notification_messages.NOTIFICATION_MESSAGES["REGISTER"]}
        )
