from vendorx_integration.parser import parse_latest


def _payload(measurements):
    return {
        "site_id": "S001",
        "timestamp": 1719763200,
        "devices": [{"device_id": "INV-1", "type": "inverter", "measurements": measurements}],
    }


def test_parse_latest_maps_fields():
    readings = parse_latest(
        _payload(
            {
                "battery_soc_pct": 87.5,
                "pv_power_w": 4210,
                "grid_power_w": -1200,
                "battery_power_w": 800,
            }
        )
    )

    assert len(readings) == 1
    assert readings[0].device_id == "INV-1"
    assert readings[0].fields == {
        "soc": 87.5,
        "pv_power": 4210,
        "grid_power": -1200,
        "battery_power": 800,
    }
    # Timestamps are emitted as ISO-8601 strings in UTC.
    assert readings[0].timestamp_utc.endswith("Z")


def test_parse_latest_partial_payload_keeps_present_fields():
    readings = parse_latest(_payload({"pv_power_w": 4210, "grid_power_w": -1200}))

    assert len(readings) == 1
    assert readings[0].fields == {"pv_power": 4210, "grid_power": -1200}


def test_parse_latest_no_devices_returns_empty():
    assert parse_latest({"site_id": "S017", "timestamp": 1719763200}) == []
