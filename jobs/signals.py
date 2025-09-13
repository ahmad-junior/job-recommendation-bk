from django.db.models.signals import post_save
from django.dispatch import receiver

import constants.notification_messages as notification_messages
import jobs.models as job_models
import notifications.api.persistence as notification_persistence
from JRS import settings

User = settings.AUTH_USER_MODEL


@receiver(post_save, sender=job_models.JobApplication)
def job_application_notification(sender, instance, created, **kwargs):
    """
    Signal to create notifications when a JobApplication is submitted.
    - Sends notification to the applicant.
    - Sends notification to the employer of the job.
    """
    if not created:
        return

    job = instance.job
    applicant = instance.applicant
    employer = job.admin

    placeholders = {
        "job_title": job.title,
        "applicant_name": applicant.username,
        "offering_company": job.offering_company,
    }

    notifications_to_create = [
        ("JOB_APPLIED", applicant),
        ("JOB_APPLICATION_RECEIVED", employer),
    ]

    for notif_key, target_user in notifications_to_create:
        template = notification_messages.NOTIFICATION_MESSAGES[notif_key]

        notification_persistence.NotificationPersistence.create_notification(
            {
                "user": target_user.id,
                "title": template["title"],
                "message": template["message"].format(**placeholders),
                "type": template["type"],
            }
        )
