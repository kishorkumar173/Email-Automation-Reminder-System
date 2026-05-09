import smtplib
import logging

from email.message import EmailMessage

from src.config import (
    EMAIL,
    PASSWORD,
    SMTP_SERVER,
    SMTP_PORT,
    DRY_RUN
)

logging.basicConfig(
    filename="logs/email_logs.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def send_email(to_email, subject, body):

    if DRY_RUN:
        print(f"[DRY RUN] Email simulated for: {to_email}")

        logging.info(f"DRY RUN SUCCESS -> {to_email}")

        return "DRY_RUN_SUCCESS"

    try:

        msg = EmailMessage()

        msg["Subject"] = subject
        msg["From"] = EMAIL
        msg["To"] = to_email

        msg.set_content(body)

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:

            smtp.starttls()

            smtp.login(EMAIL, PASSWORD)

            smtp.send_message(msg)

        print(f"Email sent to {to_email}")

        logging.info(f"SUCCESS -> {to_email}")

        return "SUCCESS"

    except Exception as error:

        print(f"Failed to send email to {to_email}")

        logging.error(f"FAILED -> {to_email} -> {str(error)}")

        return "FAILED"