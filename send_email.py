import smtplib
import logging
from email.message import EmailMessage
from email.utils import formataddr
import mimetypes
from pathlib import Path


# --- basic logging setup (you can move this to your main script) ---
logging.basicConfig(
    level=logging.DEBUG,  # change to INFO if too noisy
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
# ------------------------------------------------------------------


def send_email_via_relay(
    smtp_host: str,
    smtp_port: int,
    sender_name: str,
    sender_email: str,
    recipient_name: str,
    recipient_email: str,
    subject: str,
    body: str,
    attachment_path: str | None = None,
    smtp_debug: bool = False,
) -> bool:
    """
    Send an email via an SMTP relay, with logging for troubleshooting.

    Returns True if sending appears successful, False otherwise.
    """

    logger.info("Preparing email to send")
    logger.debug(
        "SMTP host=%s port=%s sender=%s <%s> recipient=%s <%s>",
        smtp_host, smtp_port, sender_name, sender_email, recipient_name, recipient_email
    )

    # Build the email
    msg = EmailMessage()
    msg["From"] = formataddr((sender_name, sender_email))
    msg["To"] = formataddr((recipient_name, recipient_email))
    msg["Subject"] = subject
    msg.set_content(body)

    # Optional attachment
    if attachment_path:
        path = Path(attachment_path)
        logger.debug("Attachment path provided: %s", attachment_path)

        if not path.is_file():
            logger.error("Attachment not found: %s", attachment_path)
            raise FileNotFoundError(f"Attachment not found: {attachment_path}")

        mime_type, _ = mimetypes.guess_type(path.name)
        if mime_type is None:
            maintype, subtype = "text", "plain"
        else:
            maintype, subtype = mime_type.split("/", 1)

        logger.debug(
            "Adding attachment: %s (MIME: %s/%s)",
            path.name, maintype, subtype
        )

        with path.open("rb") as f:
            file_data = f.read()

        msg.add_attachment(
            file_data,
            maintype=maintype,
            subtype=subtype,
            filename=path.name,
        )

    # Send via SMTP relay
    try:
        logger.info("Connecting to SMTP server %s:%s", smtp_host, smtp_port)
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            if smtp_debug:
                # Print SMTP conversation to stdout
                server.set_debuglevel(1)

            # server.ehlo()  # usually automatic
            # If relay requires STARTTLS, uncomment:
            # logger.info("Starting TLS")
            # server.starttls()
            # server.ehlo()

            # If relay requires auth, uncomment and fill in:
            # logger.info("Logging in to SMTP relay")
            # server.login("username", "password")

            logger.info("Sending email message")
            server.send_message(msg)

        logger.info("Email send completed without exception")
        return True

    except Exception as e:
        logger.exception("Failed to send email: %s", e)
        return False
