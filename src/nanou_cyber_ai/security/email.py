"""Security-sensitive transactional email delivery for account recovery."""

from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import quote, urlsplit

from nanou_cyber_ai.settings import settings


class EmailDeliveryError(RuntimeError):
    """Raised when the configured transactional email service is unavailable."""


def password_reset_email_configured() -> bool:
    values = (settings.smtp_host, settings.smtp_from, settings.password_reset_base_url)
    username = settings.smtp_username
    password = settings.smtp_password
    return (
        all(isinstance(value, str) and value.strip() for value in values)
        and ((username is None and password is None) or (bool(username) and password is not None))
        and _valid_base_url(settings.password_reset_base_url or "")
    )


def _valid_base_url(value: str) -> bool:
    parsed = urlsplit(value)
    return (
        parsed.scheme == "https"
        and bool(parsed.hostname)
        and parsed.username is None
        and parsed.password is None
        and not parsed.query
        and not parsed.fragment
    )


def send_password_reset_email(*, recipient: str, token: str) -> None:
    """Send a reset link without logging or returning its bearer token."""
    if not password_reset_email_configured():
        raise EmailDeliveryError("Password recovery email is not configured.")

    base_url = (settings.password_reset_base_url or "").rstrip("/")
    reset_url = f"{base_url}/#reset-password?token={quote(token, safe='')}"
    message = EmailMessage()
    message["Subject"] = "Réinitialisation du mot de passe — Nanou Cyber Defense AI"
    message["From"] = settings.smtp_from
    message["To"] = recipient
    message.set_content(
        f"""Une demande de réinitialisation du mot de passe de votre compte
Nanou Cyber Defense AI a été reçue.

Ouvrez ce lien sécurisé pour définir un nouveau mot de passe :
{reset_url}

Ce lien est valable pendant {settings.password_reset_token_ttl_minutes} minutes
et ne peut être utilisé qu'une seule fois. Il invalide les sessions existantes.
Si vous n'avez pas demandé cette réinitialisation, ignorez ce message.
"""
    )

    context = ssl.create_default_context()
    try:
        if settings.smtp_use_ssl:
            with smtplib.SMTP_SSL(
                settings.smtp_host, settings.smtp_port, timeout=12, context=context
            ) as client:
                _send(client, message)
        else:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=12) as client:
                client.ehlo()
                client.starttls(context=context)
                client.ehlo()
                _send(client, message)
    except (OSError, smtplib.SMTPException) as exc:
        raise EmailDeliveryError("Transactional email delivery failed.") from exc


def _send(client: smtplib.SMTP, message: EmailMessage) -> None:
    if settings.smtp_username and settings.smtp_password is not None:
        client.login(settings.smtp_username, settings.smtp_password.get_secret_value())
    client.send_message(message)
