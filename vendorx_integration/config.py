import os

VENDOR_X_BASE_URL = os.environ.get("VENDOR_X_BASE_URL", "https://api.vendor-x.com/v1")

REQUEST_TIMEOUT_SECONDS = int(os.environ.get("VENDOR_X_TIMEOUT", "30"))
MAX_RETRIES = int(os.environ.get("VENDOR_X_MAX_RETRIES", "4"))
RETRY_BACKOFF_SECONDS = float(os.environ.get("VENDOR_X_BACKOFF", "1.0"))
MAX_CONCURRENCY = int(os.environ.get("VENDOR_X_MAX_CONCURRENCY", "20"))


def load_token() -> str:
    token = os.environ.get("VENDOR_X_API_TOKEN")
    if not token:
        raise RuntimeError("VENDOR_X_API_TOKEN is not set")
    return token
