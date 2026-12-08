"""Outgoing email over SMTP (works with Resend, Brevo, Gmail app passwords, etc.).

Without SMTP_HOST, emails are not sent: the message is logged, and outside production the API also
returns the link (`dev_link`) so the flow can be tested locally."""
import logging
import os
import smtplib
import ssl
from email.message import EmailMessage

log = logging.getLogger("skillmind.mail")


def configured() -> bool:
    return bool(os.getenv("SMTP_HOST"))


def production() -> bool:
    return os.getenv("SKILLMIND_ENV") == "production"


def site_url() -> str:
    return os.getenv("SKILLMIND_SITE_URL", "http://localhost:3000").rstrip("/")


def send(to: str, subject: str, text: str) -> None:
    if not configured():
        log.warning("SMTP not configured; email to %s not sent. Subject: %s\n%s", to, subject, text)
        return
    msg = EmailMessage()
    msg["From"] = os.getenv("SMTP_FROM", "SkillMind <no-reply@localhost>")
    msg["To"], msg["Subject"] = to, subject
    msg.set_content(text)
    host, port = os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))
    try:
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=15)
        else:
            server = smtplib.SMTP(host, port, timeout=15)
            server.starttls(context=ssl.create_default_context())
        with server:
            if os.getenv("SMTP_USER"):
                server.login(os.environ["SMTP_USER"], os.getenv("SMTP_PASSWORD", ""))
            server.send_message(msg)
    except (OSError, smtplib.SMTPException):
        log.exception("Sending email to %s failed", to)
