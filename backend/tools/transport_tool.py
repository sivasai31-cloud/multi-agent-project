from typing import Optional
from urllib.parse import quote_plus
from schemas.agent_response import TransportOptionSummary


def build_transport_summary(
    starting_location: str,
    destination: str,
    distance_km: Optional[float],
    preferred_transport: str,
    num_travelers: int,
    currency: str = "INR",
    budget_category: str = "standard",
) -> TransportOptionSummary:
    """
    Estimate Indian/intercity transportation details based on distance and mode.
    Never invents train numbers, schedules, or seat availability; provides official
    booking/directions links and clearly labels estimated fares.
    """
    mode = preferred_transport.lower().strip()
    road_km = round(distance_km * 1.22, 1) if distance_km is not None else None

    speed_kmh = {
        "flight": 620.0,
        "train": 65.0,
        "bus": 48.0,
        "car": 55.0,
        "self-drive": 55.0,
        "bike": 45.0,
    }.get(mode, 60.0)

    duration_hrs = None
    if road_km is not None:
        base_hrs = (distance_km if mode == "flight" else road_km) / speed_kmh
        if mode == "flight":
            base_hrs += 2.0  # airport check-in/transfer overhead
        duration_hrs = round(max(1.0, base_hrs), 1)

    # INR round-trip per-person rate estimates (converted if USD/EUR/GBP)
    inr_per_km = {
        "flight": 5.5,
        "train": 1.6,
        "bus": 1.8,
        "car": 6.5,
        "self-drive": 5.0,
        "bike": 2.4,
    }.get(mode, 2.0)

    cat_mult = {
        "backpacker": 0.65,
        "budget": 0.85,
        "standard": 1.0,
        "premium": 1.45,
        "luxury": 2.1,
    }.get(budget_category.lower(), 1.0)

    dist_for_cost = (distance_km if distance_km is not None else 550.0) * 2  # round-trip
    if mode in ("car", "self-drive"):
        # Shared vehicle cost
        est_inr = max(1800.0, dist_for_cost * inr_per_km * cat_mult)
    else:
        est_inr = max(800.0, dist_for_cost * inr_per_km * cat_mult * num_travelers)

    if currency.upper() == "INR":
        est_cost = round(est_inr, 2)
    else:
        est_cost = round(est_inr / 84.0, 2)

    provider_link = f"https://www.google.com/maps/dir/?api=1&origin={quote_plus(starting_location)}&destination={quote_plus(destination)}"
    if mode == "train":
        provider_link = "https://www.irctc.co.in/nget/train-search"
    elif mode == "bus":
        provider_link = "https://www.redbus.in/"
    elif mode == "flight":
        provider_link = f"https://www.google.com/travel/flights?q=Flights+from+{quote_plus(starting_location)}+to+{quote_plus(destination)}"

    notes = (
        f"Estimated round-trip {mode} fare for {num_travelers} traveler(s). "
        "Live train/bus/flight schedules and seat availability must be checked on the official provider portal."
    )

    return TransportOptionSummary(
        starting_point=starting_location,
        destination=destination,
        estimated_distance_km=road_km,
        estimated_duration_hours=duration_hrs,
        transport_type=mode,
        estimated_cost=est_cost,
        provider_link=provider_link,
        notes=notes,
        data_source="estimated (route distance via OpenStreetMap/Maps)",
    )
