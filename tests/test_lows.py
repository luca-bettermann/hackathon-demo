"""Daily working-hours lows (08:00–19:00 inclusive, local time) from an Open-Meteo response."""
import copy
import json
from datetime import date
from pathlib import Path

from weather import working_hours_lows

FIXTURE = Path(__file__).parent / "fixtures" / "open_meteo_two_sites.json"


def load_sites_response():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_lows_match_hand_reading_of_saved_response():
    munich, eindhoven = load_sites_response()
    # Expected values read by hand from the 08:00–19:00 hourly values in the fixture.
    assert working_hours_lows(munich) == [
        (date(2026, 12, 8), -3.5),
        (date(2026, 12, 9), 0.4),
        (date(2026, 12, 10), 3.9),
    ]
    assert working_hours_lows(eindhoven) == [
        (date(2026, 12, 8), 0.9),
        (date(2026, 12, 9), 4.6),
        (date(2026, 12, 10), 9.2),  # 07:00 is 9.0 and must not count
    ]


def test_window_includes_19_and_excludes_07_and_20():
    munich = copy.deepcopy(load_sites_response()[0])
    hourly = munich["hourly"]
    for i, t in enumerate(hourly["time"]):
        if t.startswith("2026-12-08"):
            hour = t[11:13]
            if hour in ("07", "20"):
                hourly["temperature_2m"][i] = -30.0
            elif hour == "19":
                hourly["temperature_2m"][i] = -10.0
    assert working_hours_lows(munich)[0] == (date(2026, 12, 8), -10.0)
