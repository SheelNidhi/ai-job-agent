===========
import smtplib
import os
import requests
from email.mime.text import MIMEText
from loguru import logger

def notify(message: str, level: str = "info"):
    """Send a single event notification (apply success / failure)."""
    logger.info(f"[NOTIFY] {message}")
    _send_telegram(message)
    if level == "error":
        _send_email(subject="⚠️ Job Agent Alert", body=message)


def send_daily_summary(applied: int, failed: int, skipped: int):
    """Send end-of-run summary via email and Telegram."""
    body = (
        f"📋 Job Agent Daily Summary\n"
        f"──────────────────────────\n"
        f"✅ Applied  : {applied}\n"
        f"❌ Failed   : {failed}\n"
        f"⏭️  Skipped  : {skipped}\n"
        f"──────────────────────────\n"
        f"Total processed: {applied + failed + skipped}"
    )
    _send_email(subject="📋 Job Agent Daily Summary", body=body)
    _send_telegram(body)


def _send_telegram(text: str):
    token   = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        logger.debug("Telegram credentials not set — skipping Telegram notification")
        return
    try:
        resp = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=5,
        )
        resp.raise_for_status()
    except Exception as e:
        logger.warning(f"Telegram notification failed: {e}")


def _send_email(subject: str, body: str):
    sender = os.getenv("NOTIFY_EMAIL")
    pwd    = os.getenv("NOTIFY_EMAIL_PASS")
    if not sender or not pwd:
        logger.debug("Email credentials not set — skipping email notification")
        return
    try:
        msg            = MIMEText(body)
        msg["Subject"] = subject
        msg["From"]    = sender
        msg["To"]      = sender  # sends to yourself
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(sender, pwd)
            s.send_message(msg)
        logger.info(f"Email sent: {subject}")
    except Exception as e:
        logger.warning(f"Email notification failed: {e}")
