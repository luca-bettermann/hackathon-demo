"""Open-Meteo forecast and the daily working-hours lows derived from it."""
from datetime import date, datetime

WORK_START_HOUR = 8
WORK_END_HOUR = 19  # inclusive


def working_hours_lows(location: dict) -> list[tuple[date, float]]:
    """Lowest temperature between 08:00 and 19:00 (inclusive) per local day, in day order.

    `location` is one site's Open-Meteo response requested with `timezone=auto`,
    so its `hourly.time` values are already in the site's local time.
    """
    hourly = location["hourly"]
    lows: dict[date, float] = {}
    for stamp, temp in zip(hourly["time"], hourly["temperature_2m"]):
        moment = datetime.fromisoformat(stamp)
        if temp is None or not WORK_START_HOUR <= moment.hour <= WORK_END_HOUR:
            continue
        day = moment.date()
        lows[day] = min(temp, lows.get(day, temp))
    return sorted(lows.items())


def round_half_away(value: float) -> int:
    """Round to whole degrees, halves away from zero (−2.5 → −3, 2.5 → 3)."""
    magnitude = int(abs(value) + 0.5)
    return -magnitude if value < 0 else magnitude


def format_temp(value: float) -> str:
    """Whole °C with a true minus sign, e.g. `−4 °C`; never `−0`."""
    degrees = round_half_away(value)
    return f"{'−' if degrees < 0 else ''}{abs(degrees)} °C"


def expander_title(city: str, lows: list[tuple[date, float]]) -> str:
    """`Munich · Tue −2 °C · Wed −4 °C · Thu 1 °C`."""
    days = " · ".join(f"{day:%a} {format_temp(low)}" for day, low in lows)
    return f"{city} · {days}"


FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_forecast(sites) -> list[dict]:
    """One Open-Meteo request for all sites: 72 hourly temperatures each, in local time.

    Returns one response per site, in the same order as `sites`.
    """
    import requests

    params = {
        "latitude": ",".join(str(s.latitude) for s in sites),
        "longitude": ",".join(str(s.longitude) for s in sites),
        "hourly": "temperature_2m",
        "timezone": "auto",
        "forecast_days": 3,
    }
    response = requests.get(FORECAST_URL, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else [data]
