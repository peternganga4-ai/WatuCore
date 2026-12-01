"""Outgoing email over SMTP (MAIL_* settings)."""

from email.message import EmailMessage
import smtplib

from flask import current_app

from app.core.errors import EmailDeliveryError

SENT, LOGGED = "sent", "logged"


def send_email(to: str, subject: str, body: str) -> str:
    """Send a plain-text email and return SENT, or LOGGED when it was only logged.

    Without MAIL_SERVER, development and test runs log the message instead of
    sending it (this may include one-time links, which is acceptable only
    locally). Callers report LOGGED to the user so a log line is never presented
    as a delivered email. Production refuses to start without MAIL_SERVER (see
    core/production_checks.py), and raises here as a last resort.
    """
    host = current_app.config.get("MAIL_SERVER")
    if not host:
        if current_app.debug or current_app.testing:
            current_app.logger.info("Email not sent (no MAIL_SERVER) to=%s subject=%s\n%s",
                                    to, subject, body)
            return LOGGED
        raise RuntimeError("Email delivery is not configured (MAIL_SERVER).")
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = current_app.config["MAIL_DEFAULT_SENDER"]
    message["To"] = to
    message.set_content(body)
    try:
        with smtplib.SMTP(host, current_app.config["MAIL_PORT"], timeout=15) as smtp:
            if current_app.config["MAIL_USE_TLS"]:
                smtp.starttls()
            if current_app.config.get("MAIL_USERNAME"):
                smtp.login(current_app.config["MAIL_USERNAME"],
                           current_app.config["MAIL_PASSWORD"] or "")
            smtp.send_message(message)
    except (smtplib.SMTPException, OSError) as error:
        # The body can hold one-time links: log only the subject and failure type.
        current_app.logger.warning("Email delivery failed subject=%s error=%s",
                                   subject, type(error).__name__)
        raise EmailDeliveryError() from error
    return SENT
