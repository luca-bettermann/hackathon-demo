"""Expander title: city and its three working-hours lows, rounded to whole °C."""
from datetime import date

from weather import expander_title


def test_title_shows_city_weekdays_and_rounded_lows():
    lows = [(date(2026, 12, 8), -3.5), (date(2026, 12, 9), 0.4), (date(2026, 12, 10), 3.9)]
    assert expander_title("Munich", lows) == "Munich · Tue −4 °C · Wed 0 °C · Thu 4 °C"


def test_halves_round_away_from_zero_and_no_negative_zero():
    lows = [(date(2026, 12, 8), -2.5), (date(2026, 12, 9), 2.5), (date(2026, 12, 10), -0.4)]
    assert expander_title("X", lows) == "X · Tue −3 °C · Wed 3 °C · Thu 0 °C"
