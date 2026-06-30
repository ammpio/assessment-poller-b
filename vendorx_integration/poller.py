import asyncio
import logging

import aiohttp

from vendorx_integration.client import VendorXClient
from vendorx_integration.config import load_token
from vendorx_integration.parser import Reading, parse_latest

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("vendorx_integration")


def push_to_raw_queue(readings: list[Reading]) -> None:
    """Hand normalized readings to the AMMP raw data queue (placeholder)."""
    for reading in readings:
        logger.info("queued %s @ %s: %s", reading.device_id, reading.timestamp_utc, reading.fields)


async def poll_all_sites() -> None:
    token = load_token()
    client = VendorXClient(token)
    headers = {"Authorization": f"Bearer {token}"}

    async with aiohttp.ClientSession(headers=headers) as session:
        site_ids = await client.get_site_ids(session)
        logger.info("Polling %d sites", len(site_ids))

        tasks = [client.get_latest(session, site_id) for site_id in site_ids]
        payloads = await asyncio.gather(*tasks, return_exceptions=True)

    # Keep only the sites that returned successfully.
    payloads = [p for p in payloads if not isinstance(p, Exception)]

    for payload in payloads:
        push_to_raw_queue(parse_latest(payload))


if __name__ == "__main__":
    asyncio.run(poll_all_sites())
