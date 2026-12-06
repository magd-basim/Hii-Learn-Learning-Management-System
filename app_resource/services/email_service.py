import logging
import smtplib
from email.message import EmailMessage
from html import escape

from app_resource.core.config import settings
from app_resource.core.exceptions import EmailSendingErrorMB


logger = logging.getLogger(__name__)


class EmailServiceMB:

    def send_emailMB(
        self,
        recipient: str,
        subject: str,
        body: str,
        html_body: str | None = None,
    ):

        message = EmailMessage()

        message["Subject"] = subject
        message["From"] = settings.SMTP_FROM_EMAIL
        message["To"] = recipient

        message.set_content(body)

        if html_body:
            message.add_alternative(
                html_body,
                subtype="html",
            )

        try:
            with smtplib.SMTP(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                timeout=15
            ) as smtp:

                if settings.SMTP_USE_TLS:
                    smtp.starttls()

                smtp.login(
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD.get_secret_value()
                )

                smtp.send_message(message)

        except Exception as exc:
            logger.exception("Email delivery failed")
            raise EmailSendingErrorMB(
                "Unable to send email"
            ) from exc

    def send_verification_emailMB(
        self,
        recipient: str,
        token: str
    ):

        verification_url = (
            f"{settings.EMAIL_VERIFICATION_URL}?token={token}"
        )

        body = (
            "Hello,\n\n"
            "Please verify your email using the following link:\n"
            f"{verification_url}\n\n"
            "This link expires after the configured verification period."
        )

        safe_url = escape(verification_url)

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <body>
            <h2>Welcome to Hii Learn</h2>
            <p>Please verify your email address.</p>
            <p>
                <a href="{safe_url}">
                    Verify Email Address
                </a>
            </p>
            <p>
                This link expires after the configured verification period.
            </p>
        </body>
        </html>
        """

        self.send_emailMB(
            recipient,
            "Hii Learn - Verify Your Email",
            body,
            html_body,
        )

    def send_password_reset_emailMB(
        self,
        recipient: str,
        token: str
    ):

        reset_url = (
            f"{settings.PASSWORD_RESET_URL}?token={token}"
        )

        body = (
            "Hello,\n\n"
            "Use the following link to reset your password:\n"
            f"{reset_url}\n\n"
            "If you did not request this operation, ignore this email."
        )

        safe_url = escape(reset_url)

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <body>
            <h2>Hii Learn - Password Reset</h2>
            <p>Use the following link to reset your password.</p>
            <p>
                <a href="{safe_url}">
                    Reset Password
                </a>
            </p>
            <p>
                If you did not request this operation, ignore this email.
            </p>
        </body>
        </html>
        """

        self.send_emailMB(
            recipient,
            "Hii Learn - Password Reset",
            body,
            html_body,
        )

    def send_otp_emailMB(
        self,
        recipient: str,
        code: str,
        expire_minutes: int,
    ):

        body = (
            "Hello,\n\n"
            "Your Hii Learn verification code is:\n"
            f"{code}\n\n"
            f"This code expires in {expire_minutes} minutes.\n"
            "Do not share this code with anyone."
        )

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <body>
            <h2>Hii Learn - Verification Code</h2>
            <p>Your verification code is:</p>
            <h1>{escape(code)}</h1>
            <p>This code expires in {expire_minutes} minutes.</p>
            <p>Do not share this code with anyone.</p>
        </body>
        </html>
        """

        self.send_emailMB(
            recipient=recipient,
            subject="Hii Learn - Verification Code",
            body=body,
            html_body=html_body,
        )