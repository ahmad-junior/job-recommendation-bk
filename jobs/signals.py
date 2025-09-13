from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

import constants.notification_messages as notification_messages
import jobs.models as job_models
import notifications.api.persistence as notification_persistence
from JRS import settings

User = settings.AUTH_USER_MODEL


def send_job_notification(event_key: str, user, placeholders: dict) -> None:
    """
    Utility to send a job-related notification using pre-defined templates.
    """
    template = notification_messages.NOTIFICATION_MESSAGES[event_key]
    notification_persistence.NotificationPersistence.create_notification(
        {
            "user": user.id,
            "title": template["title"],
            "message": template["message"].format(**placeholders),
            "type": template["type"],
        }
    )


@receiver(post_save, sender=job_models.JobApplication)
def handle_job_application_events(sender, instance, created, **kwargs):
    job = instance.job
    applicant = instance.applicant
    employer = job.admin

    placeholders = {
        "job_title": job.title,
        "offering_company": job.offering_company,
        "applicant_name": applicant.name,
    }

    if created:
        send_job_notification("JOB_APPLIED", applicant, placeholders)
        send_job_notification("JOB_APPLICATION_RECEIVED", employer, placeholders)
    else:
        if instance.status == "accepted":
            send_job_notification("JOB_APPLICATION_ACCEPTED", applicant, placeholders)
        elif instance.status == "rejected":
            send_job_notification("JOB_APPLICATION_REJECTED", applicant, placeholders)
        elif instance.status == "reviewed":
            send_job_notification("JOB_APPLICATION_VIEWED", applicant, placeholders)


@receiver(post_delete, sender=job_models.JobApplication)
def handle_job_withdrawn(sender, instance, **kwargs):
    job = instance.job
    applicant = instance.applicant
    employer = job.admin

    placeholders = {
        "job_title": job.title,
        "offering_company": job.offering_company,
        "applicant_name": applicant.name,
    }

    send_job_notification("JOB_WITHDRAWN", applicant, placeholders)
    send_job_notification("JOB_APPLICATION_WITHDRAWN", employer, placeholders)
