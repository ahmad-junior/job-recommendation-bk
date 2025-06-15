import os

from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

import constants.response_messages as response_messages
from users import models as user_models


def send_otp_email(
    user: user_models.User,
    otp: str,
    template: str = response_messages.OTP_TEMPLATE,
    subject: str = response_messages.OTP_SUBJECT,
) -> None:
    """
    Send an OTP email notification using an HTML template.

    Args:
        email (str): The recipient's email address.
        otp (str): The OTP code to be included in the email.
        template (str): The path to the HTML template for the email content.
        subject (str): The subject line of the email.

    Returns:
        None
    """
    from_email = os.environ.get("DEFAULT_FROM_EMAIL")

    context = {"otp": otp, "name": user.name}
    html_message = render_to_string(template, context)
    plain_message = strip_tags(html_message)

    send_mail(
        subject,
        plain_message,
        from_email,
        [user.email],
        html_message=html_message,
        fail_silently=False,
    )
