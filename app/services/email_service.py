import logging, smtplib, ssl
from email.message import EmailMessage
from app.core.config import get_settings

def send_reset(to: str, token: str) -> None:
    s = get_settings()
    if not s.smtp_host: return
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = s.mail_from, to, "Password reset"
    msg.set_content(f"Your password reset token (valid 15 minutes):\n\n{token}\n\nIf you didn't ask for this, ignore this email.")
    try:
        with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=20) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            if s.smtp_user: smtp.login(s.smtp_user, s.smtp_password)
            smtp.send_message(msg)
    except (OSError, smtplib.SMTPException):
        logging.getLogger("rag.auth").error("reset_email_failed", exc_info=True)
