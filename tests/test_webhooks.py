import hashlib
import hmac
import os

from sqlalchemy import select

from src.models import WebhookEvent


def signature(payload: bytes) -> str:
    secret = os.getenv("WEBHOOK_SECRET", "change-me-webhook-secret")
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def test_valid_webhook_is_accepted_and_processed(client, test_engine):
    payload = b'{"event":"customer.created","customer_id":42}'
    response = client.post(
        "/webhooks/customer-events",
        content=payload,
        headers={"X-Signature": signature(payload), "Content-Type": "application/json"},
    )
    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}

    with test_engine.connect() as connection:
        event = connection.execute(select(WebhookEvent.__table__)).mappings().one()
    assert event["payload"] == payload.decode()


def test_tampered_webhook_returns_401(client):
    original = b'{"event":"customer.created"}'
    tampered = b'{"event":"customer.deleted"}'
    response = client.post(
        "/webhooks/customer-events",
        content=tampered,
        headers={"X-Signature": signature(original)},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid signature"


def test_missing_webhook_signature_returns_401(client):
    response = client.post(
        "/webhooks/customer-events",
        content=b'{"event":"customer.created"}',
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid signature"
