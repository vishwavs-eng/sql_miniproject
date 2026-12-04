"""Send a correctly signed webhook, then demonstrate a tampered request."""
import hashlib
import hmac
import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()

URL = os.getenv("WEBHOOK_URL", "http://127.0.0.1:8000/webhooks/customer-events")
SECRET = os.getenv("WEBHOOK_SECRET", "change-me-webhook-secret")


def make_signature(body: bytes) -> str:
    digest = hmac.new(SECRET.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


payload = json.dumps(
    {"event": "customer.created", "customer_id": 101},
    separators=(",", ":"),
).encode("utf-8")

valid = requests.post(URL, data=payload, headers={"X-Signature": make_signature(payload)})
print("Valid signature:", valid.status_code, valid.text)

tampered = payload + b" "
invalid = requests.post(URL, data=tampered, headers={"X-Signature": make_signature(payload)})
print("Tampered payload:", invalid.status_code, invalid.text)
