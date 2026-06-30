import logging
from datetime import datetime
from typing import List, NamedTuple

from vendorx_integration.mapping import get_mapping

logger = logging.getLogger(__name__)


class Reading(NamedTuple):
    device_id: str
    timestamp_utc: str
    fields: dict


def parse_latest(payload: dict) -> List[Reading]:
    """Parse a Vendor X ``/latest`` payload into normalized readings."""
    site_id = payload.get("site_id", "<unknown>")

    devices = payload.get("devices")
    if not devices:
        logger.warning("Payload for site %s contains no devices", site_id)
        return []

    epoch = payload.get("timestamp")
    if epoch is None:
        logger.warning("Payload for site %s is missing a timestamp", site_id)
        return []

    # Vendor X reports the reading time as an epoch in seconds; convert to ISO-8601.
    timestamp_utc = datetime.fromtimestamp(epoch).isoformat() + "Z"

    mapping = get_mapping("vendor_x")
    readings: List[Reading] = []
    for device in devices:
        device_id = device.get("device_id")
        measurements = device.get("measurements", {})
        fields = mapping.normalize(measurements)
        if not fields:
            logger.debug("No mappable fields for device %s on site %s", device_id, site_id)
            continue
        readings.append(Reading(device_id=device_id, timestamp_utc=timestamp_utc, fields=fields))
    return readings
