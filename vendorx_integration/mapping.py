"""Configurable field-mapping framework for vendor measurement normalization.

Each vendor integration registers a :class:`VendorMapping` describing how raw
vendor measurement keys translate into AMMP canonical fields, including optional
unit conversions. New vendors can be onboarded by registering a mapping here,
without touching parser logic.
"""

from dataclasses import dataclass, field
from typing import Callable, Dict, Optional

UnitConverter = Callable[[float], float]


@dataclass(frozen=True)
class FieldMapping:
    canonical_name: str
    converter: Optional[UnitConverter] = None

    def apply(self, value: float) -> float:
        return self.converter(value) if self.converter else value


@dataclass(frozen=True)
class VendorMapping:
    vendor: str
    fields: Dict[str, FieldMapping] = field(default_factory=dict)

    def normalize(self, measurements: dict) -> dict:
        """Map a vendor measurement dict onto canonical fields.

        Only keys that are actually present in ``measurements`` are emitted, so a
        partial payload yields a partial — but valid — result.
        """
        normalized = {}
        for vendor_key, mapping in self.fields.items():
            if vendor_key in measurements:
                normalized[mapping.canonical_name] = mapping.apply(measurements[vendor_key])
        return normalized


_REGISTRY: Dict[str, VendorMapping] = {}


def register(mapping: VendorMapping) -> None:
    _REGISTRY[mapping.vendor] = mapping


def get_mapping(vendor: str) -> VendorMapping:
    if vendor not in _REGISTRY:
        raise KeyError(f"No mapping registered for vendor '{vendor}'")
    return _REGISTRY[vendor]


# --- Vendor X registration ---------------------------------------------------
register(
    VendorMapping(
        vendor="vendor_x",
        fields={
            "battery_soc_pct": FieldMapping("soc"),
            "pv_power_w": FieldMapping("pv_power"),
            "grid_power_w": FieldMapping("grid_power"),
            "battery_power_w": FieldMapping("battery_power"),
        },
    )
)
