"""
Email service for sending notifications
"""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Optional

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


async def send_email(
    to_emails: List[str],
    subject: str,
    html_content: str,
    text_content: Optional[str] = None,
) -> bool:
    """Send email using SMTP"""

    if not settings.SMTP_HOST:
        logger.warning("SMTP not configured, skipping email")
        return False

    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAILS_FROM_EMAIL
        msg["To"] = ", ".join(to_emails)

        # Add text content
        if text_content:
            text_part = MIMEText(text_content, "plain")
            msg.attach(text_part)

        # Add HTML content
        html_part = MIMEText(html_content, "html")
        msg.attach(html_part)

        # Send email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_TLS:
                server.starttls()

            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)

            server.send_message(msg)

        logger.info(f"Email sent successfully to {', '.join(to_emails)}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False


async def send_password_reset_email(email: str, reset_token: str) -> bool:
    """Send password reset email"""

    subject = "Password Reset - SIM Analytics Platform"

    # In production, this would be a proper template
    html_content = f"""
    <html>
        <body>
            <h2>Password Reset Request</h2>
            <p>You have requested to reset your password for the SIM Analytics Platform.</p>
            <p>Please use the following token to reset your password:</p>
            <p><strong>{reset_token}</strong></p>
            <p>This token will expire in 1 hour.</p>
            <p>If you did not request this reset, please ignore this email.</p>
        </body>
    </html>
    """

    text_content = f"""
    Password Reset Request
    
    You have requested to reset your password for the SIM Analytics Platform.
    Please use the following token to reset your password:
    
    {reset_token}
    
    This token will expire in 1 hour.
    If you did not request this reset, please ignore this email.
    """

    return await send_email([email], subject, html_content, text_content)


async def send_import_completion_email(email: str, batch_id: int, status: str) -> bool:
    """Send import completion notification"""

    subject = f"Import Completed - Batch {batch_id}"

    html_content = f"""
    <html>
        <body>
            <h2>Import Process Completed</h2>
            <p>Your data import (Batch #{batch_id}) has been completed.</p>
            <p><strong>Status:</strong> {status}</p>
            <p>Please log in to the SIM Analytics Platform to view the results.</p>
        </body>
    </html>
    """

    return await send_email([email], subject, html_content)


async def send_analysis_completion_email(
    email: str, analysis_id: int, analysis_name: str
) -> bool:
    """Send analysis completion notification"""

    subject = f"Analysis Completed - {analysis_name}"

    html_content = f"""
    <html>
        <body>
            <h2>Analysis Completed</h2>
            <p>Your analysis "{analysis_name}" (ID: {analysis_id}) has been completed.</p>
            <p>Please log in to the SIM Analytics Platform to view the results and generate reports.</p>
        </body>
    </html>
    """

    return await send_email([email], subject, html_content)
