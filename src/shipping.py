from dataclasses import dataclass


@dataclass(frozen=True)
class ShipmentQuote:
    carrier: str
    zone: str
    billable_weight_kg: float
    base_cost: float
    fuel_surcharge: float
    total_cost: float
    estimated_days: int


CARRIER_RATES = {
    "standard": {"per_kg": 4.5, "base": 15.0, "fuel_pct": 8.0, "base_days": 4},
    "express": {"per_kg": 9.0, "base": 30.0, "fuel_pct": 12.0, "base_days": 2},
    "overnight": {"per_kg": 16.0, "base": 55.0, "fuel_pct": 15.0, "base_days": 1},
}

ZONE_MULTIPLIERS = {
    "metro": 1.0,
    "regional": 1.25,
    "remote": 1.6,
}


def quote_shipment(
    carrier: str,
    zone: str,
    actual_weight_kg: float,
    dims_cm: tuple[float, float, float],
    fragile: bool = False,
) -> ShipmentQuote:
    """
    Calculate dimensional vs actual weight, shipping cost, and delivery ETA.
    - Dimensional weight (kg) = (length * width * height) / 5000.0
    - Billable weight = max(actual_weight_kg, dimensional_weight)
    - Zone multiplier applies to base + weight cost before fuel surcharge
    - Fragile handling adds a flat 12.0 fee before rounding
    """
    carrier_key = carrier.strip().lower()
    zone_key = zone.strip().lower()

    if carrier_key not in CARRIER_RATES:
        raise ValueError(f"Unsupported carrier: {carrier}")
    if zone_key not in ZONE_MULTIPLIERS:
        raise ValueError(f"Unsupported zone: {zone}")
    if actual_weight_kg <= 0:
        raise ValueError("actual_weight_kg must be positive")
    if any(d <= 0 for d in dims_cm):
        raise ValueError("All dimensions must be positive")

    length, width, height = dims_cm
    # Correct dimensional weight divisor per industry standard (5000)
    dim_weight = (length * width * height) / 5000.0
    billable_weight = max(float(actual_weight_kg), dim_weight)

    rate = CARRIER_RATES[carrier_key]
    zone_mult = ZONE_MULTIPLIERS[zone_key]

    raw_shipping = (rate["base"] + billable_weight * rate["per_kg"]) * zone_mult
    if fragile:
        raw_shipping += 12.0

    # Fuel surcharge is a percentage of the raw shipping cost
    fuel_surcharge = raw_shipping * (rate["fuel_pct"] / 100.0)
    total_cost = round(raw_shipping + fuel_surcharge, 2)

    # Remote zones add one extra day; other zones use base days unchanged
    eta_days = rate["base_days"] + (1 if zone_key == "remote" else 0)

    return ShipmentQuote(
        carrier=carrier_key,
        zone=zone_key,
        billable_weight_kg=round(billable_weight, 2),
        base_cost=round(raw_shipping, 2),
        fuel_surcharge=round(fuel_surcharge, 2),
        total_cost=total_cost,
        estimated_days=eta_days,
    )