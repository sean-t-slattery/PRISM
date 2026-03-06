from __future__ import annotations

import os
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Optional


class EmailSendError(RuntimeError):
    pass


def _env(name: str, default: Optional[str] = None) -> Optional[str]:
    v = os.environ.get(name)
    return v if v is not None else default


@dataclass
class SmtpConfig:
    host: str
    port: int
    user: Optional[str] = None
    password: Optional[str] = None
    to: str = ""


def send_report_email(*, run_id: str, pdf_path: str, markets_tested: int, events_processed: int) -> None:
    """Send the report PDF via SMTP.

    Safety:
    - This is an external side-effect.
    - It is disabled unless PRISM_EMAIL_ENABLED=1.
    - Credentials are read from env vars only.
    """

    if os.environ.get("PRISM_EMAIL_ENABLED", "0") != "1":
        return

    host = _env("SMTP_HOST")
    port = int(_env("SMTP_PORT", "587") or 587)
    to = _env("SMTP_TO")
    if not host or not to:
        raise EmailSendError("Missing SMTP_HOST or SMTP_TO")

    # Support SMTP_PASS as an alias (common env naming).
    cfg = SmtpConfig(
        host=host,
        port=port,
        user=_env("SMTP_USER"),
        password=_env("SMTP_PASSWORD") or _env("SMTP_PASS"),
        to=to,
    )

    msg = EmailMessage()
    msg["Subject"] = f"PRISM Kalshi Live Report — Run {run_id}"
    msg["From"] = _env("SMTP_FROM") or cfg.user or "prism-director@localhost"
    msg["To"] = cfg.to
    msg.set_content(
        "PRISM live market evaluation completed.\n\n"
        f"Run ID: {run_id}\n"
        f"Markets tested: {markets_tested}\n"
        f"Events processed: {events_processed}\n\n"
        "The full APA-formatted report is attached.\n"
    )

    with open(pdf_path, "rb") as f:
        data = f.read()
    msg.add_attachment(data, maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))

    with smtplib.SMTP(cfg.host, cfg.port, timeout=20) as s:
        s.ehlo()
        try:
            s.starttls()
            s.ehlo()
        except Exception:
            # Allow non-TLS SMTP if server doesn’t support it.
            pass
        if cfg.user and cfg.password:
            s.login(cfg.user, cfg.password)
        s.send_message(msg)
