
import pytest

from app_resource.core.config import settings
from app_resource.core.exceptions import EmailSendingErrorMB
from app_resource.services.email_service import EmailServiceMB


class FakeSMTP:

    instances = []

    def __init__(self, host, port, timeout):

        self.host = host
        self.port = port
        self.timeout = timeout
        self.started_tls = False
        self.logged_in = False
        self.sent_messages = []

        FakeSMTP.instances.append(self)

    def __enter__(self):

        return self

    def __exit__(self, exc_type, exc_value, traceback):

        return False

    def starttls(self):

        self.started_tls = True

    def login(self, username, password):

        self.logged_in = True
        self.username = username
        self.password = password

    def send_message(self, message):

        self.sent_messages.append(message)


def test_send_email_successfully(monkeypatch):

    FakeSMTP.instances.clear()

    monkeypatch.setattr(
        "app_resource.services.email_service.smtplib.SMTP",
        FakeSMTP,
    )

    service = EmailServiceMB()

    service.send_emailMB(
        recipient="student@example.com",
        subject="Test Email",
        body="This is a test email.",
    )

    smtp_instance = FakeSMTP.instances[0]

    assert smtp_instance.host == settings.SMTP_HOST
    assert smtp_instance.port == settings.SMTP_PORT
    assert smtp_instance.timeout == 15

    assert smtp_instance.logged_in is True
    assert len(smtp_instance.sent_messages) == 1

    message = smtp_instance.sent_messages[0]

    assert message["To"] == "student@example.com"
    assert message["Subject"] == "Test Email"


def test_send_email_uses_tls_when_enabled(monkeypatch):

    FakeSMTP.instances.clear()

    monkeypatch.setattr(
        "app_resource.services.email_service.smtplib.SMTP",
        FakeSMTP,
    )

    monkeypatch.setattr(
        settings,
        "SMTP_USE_TLS",
        True,
    )

    service = EmailServiceMB()

    service.send_emailMB(
        recipient="student@example.com",
        subject="TLS Test",
        body="TLS email.",
    )

    assert FakeSMTP.instances[0].started_tls is True


def test_send_email_failure_raises_email_sending_error(
    monkeypatch,
):

    class FailingSMTP:

        def __init__(self, host, port, timeout):

            raise ConnectionError("SMTP connection failed")

    monkeypatch.setattr(
        "app_resource.services.email_service.smtplib.SMTP",
        FailingSMTP,
    )

    service = EmailServiceMB()

    with pytest.raises(EmailSendingErrorMB):

        service.send_emailMB(
            recipient="student@example.com",
            subject="Failure Test",
            body="This email should fail.",
        )
def test_send_email_with_html_alternative(monkeypatch):

    FakeSMTP.instances.clear()

    monkeypatch.setattr(
        "app_resource.services.email_service.smtplib.SMTP",
        FakeSMTP,
    )

    service = EmailServiceMB()

    service.send_emailMB(
        recipient="student@example.com",
        subject="HTML Test",
        body="Plain text version",
        html_body="<html><body><h1>HTML version</h1></body></html>",
    )

    message = FakeSMTP.instances[0].sent_messages[0]

    assert message.get_content_type() == "multipart/alternative"

    plain_part = message.get_body(
        preferencelist=("plain",)
    )

    html_part = message.get_body(
        preferencelist=("html",)
    )

    assert plain_part is not None
    assert html_part is not None

    assert "Plain text version" in plain_part.get_content()
    assert "HTML version" in html_part.get_content()


def test_send_otp_email_uses_html_and_plain_text(monkeypatch):

    FakeSMTP.instances.clear()

    monkeypatch.setattr(
        "app_resource.services.email_service.smtplib.SMTP",
        FakeSMTP,
    )

    service = EmailServiceMB()

    service.send_otp_emailMB(
        recipient="student@example.com",
        code="123456",
        expire_minutes=5,
    )

    message = FakeSMTP.instances[0].sent_messages[0]

    assert message["Subject"] == "Hii Learn - Verification Code"
    assert message.get_content_type() == "multipart/alternative"

    plain_part = message.get_body(
        preferencelist=("plain",)
    )

    html_part = message.get_body(
        preferencelist=("html",)
    )

    assert plain_part is not None
    assert html_part is not None

    assert "123456" in plain_part.get_content()
    assert "123456" in html_part.get_content()