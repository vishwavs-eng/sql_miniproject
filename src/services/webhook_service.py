from sqlalchemy.orm import Session

from src.database import SessionLocal
from src.models import WebhookEvent


def process_webhook_event(raw_body: bytes) -> None:
    """Persist the original webhook body in a separate background-task session."""
    db: Session = SessionLocal()
    try:
        event = WebhookEvent(payload=raw_body.decode("utf-8", errors="replace"))
        db.add(event)
        db.commit()
    finally:
        db.close()
