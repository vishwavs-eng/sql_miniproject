import os
import hmac

from dotenv import load_dotenv
from fastapi import Header, HTTPException, status

load_dotenv()
API_KEY = os.getenv("API_KEY", "change-me-in-.env")

def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
    if x_api_key is None or not hmac.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
    return x_api_key
