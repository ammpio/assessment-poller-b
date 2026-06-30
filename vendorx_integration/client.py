import asyncio
import logging

import aiohttp

from vendorx_integration.config import (
    MAX_CONCURRENCY,
    MAX_RETRIES,
    REQUEST_TIMEOUT_SECONDS,
    RETRY_BACKOFF_SECONDS,
    VENDOR_X_BASE_URL,
)

logger = logging.getLogger(__name__)


class VendorXClient:
    """Async client for the Vendor X REST API with retry/backoff and bounded concurrency."""

    def __init__(self, token: str):
        self._token = token
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

    async def _get(self, session: aiohttp.ClientSession, url: str) -> dict:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                async with self._semaphore:
                    async with session.get(url, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
                        resp.raise_for_status()
                        return await resp.json()
            except Exception as exc:
                if attempt == MAX_RETRIES:
                    raise
                wait = RETRY_BACKOFF_SECONDS * 2 ** (attempt - 1)
                logger.warning(
                    "Request to %s failed (attempt %d/%d): %s; retrying in %.1fs",
                    url,
                    attempt,
                    MAX_RETRIES,
                    exc,
                    wait,
                )
                await asyncio.sleep(wait)

    async def get_site_ids(self, session: aiohttp.ClientSession) -> list[str]:
        data = await self._get(session, f"{VENDOR_X_BASE_URL}/sites")
        return [site["id"] for site in data.get("sites", [])]

    async def get_latest(self, session: aiohttp.ClientSession, site_id: str) -> dict:
        return await self._get(session, f"{VENDOR_X_BASE_URL}/sites/{site_id}/latest")
