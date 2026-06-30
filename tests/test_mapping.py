from vendorx_integration.mapping import get_mapping


def test_vendor_x_mapping_normalizes_known_keys():
    mapping = get_mapping("vendor_x")
    result = mapping.normalize(
        {"battery_soc_pct": 50.0, "pv_power_w": 1000, "unknown_key": 1}
    )
    assert result == {"soc": 50.0, "pv_power": 1000}


def test_vendor_x_mapping_ignores_missing_keys():
    mapping = get_mapping("vendor_x")
    assert mapping.normalize({}) == {}
