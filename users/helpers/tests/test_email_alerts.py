import pytest
from django.core import mail

import constants.response_messages as messages
import users.helpers.email_alerts as email_alerts
from users.tests.factories import UserFactory


@pytest.mark.django_db
class TestSendOtpEmail:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.user = UserFactory.create()
        self.otp = "123456"
        self.subject = "Verify your email"
        self.template = messages.OTP_TEMPLATE

    def test_send_otp_email_sends_email(self):
        email_alerts.send_otp_email(
            user=self.user, otp=self.otp, template=self.template, subject=self.subject
        )

        assert len(mail.outbox) == 1
        email = mail.outbox[0]
        assert email.subject == self.subject
        assert self.user.email in email.to
        assert self.otp in email.body or self.otp in email.alternatives[0][0]
        assert self.user.name in email.body or self.user.name in email.alternatives[0][0]
