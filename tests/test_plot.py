"""The temperature plot in each expander: 72 hourly points, the daily working-hours lows marked."""
import json
from datetime import datetime
from pathlib import Path

from plot import plot_data, temperature_chart
from weather import expander_title

FIXTURE = Path(__file__).parent / "fixtures" / "open_meteo_two_sites.json"


def load_sites_response():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_line_has_all_72_hourly_points_per_site():
    for location in load_sites_response():
        assert len(plot_data(location).line) == 72


def test_marked_lows_are_the_lows_in_the_expander_title():
    munich, eindhoven = load_sites_response()
    # Read by hand from the 08:00–19:00 hourly values in the fixture; a tie marks its first hour.
    assert plot_data(munich).lows == [
        {"time": datetime(2026, 12, 8, 8), "temp": -3.5},
        {"time": datetime(2026, 12, 9, 9), "temp": 0.4},
        {"time": datetime(2026, 12, 10, 8), "temp": 3.9},
    ]
    assert plot_data(eindhoven).lows == [
        {"time": datetime(2026, 12, 8, 9), "temp": 0.9},
        {"time": datetime(2026, 12, 9, 8), "temp": 4.6},
        {"time": datetime(2026, 12, 10, 19), "temp": 9.2},
    ]
    # The marked lows give the title the expander shows for that site.
    marked = [(p["time"].date(), p["temp"]) for p in plot_data(munich).lows]
    assert expander_title("Munich", marked) == "Munich · Tue −4 °C · Wed 0 °C · Thu 4 °C"


def test_chart_draws_72_point_line_marked_lows_and_zero_line():
    munich = load_sites_response()[0]
    spec = temperature_chart(munich).to_dict()
    rows = {layer["mark"]["type"]: spec["datasets"][layer["data"]["name"]] for layer in spec["layer"]}
    assert len(rows["line"]) == 72
    assert [r["temp"] for r in rows["point"]] == [-3.5, 0.4, 3.9]
    assert [r["temp"] for r in rows["rule"]] == [0]
    assert len(rows["rect"]) == 3  # one working-hours band per day
