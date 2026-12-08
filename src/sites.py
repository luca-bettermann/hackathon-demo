"""The site list: data/sites.csv with columns city, latitude, longitude."""
import csv
import math
from pathlib import Path
from typing import NamedTuple


class Site(NamedTuple):
    city: str
    latitude: float
    longitude: float


class InvalidSite(NamedTuple):
    """A row whose coordinates can't be used, and why."""

    city: str
    reason: str


def _coordinate(row: dict, name: str, limit: float) -> float:
    """The row's `name` as a number within ±`limit`; ValueError with a readable reason otherwise."""
    text = (row.get(name) or "").strip()
    if not text:
        raise ValueError(f"{name} is missing")
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{name} {text!r} is not a number") from None
    if not math.isfinite(value):
        raise ValueError(f"{name} {text!r} is not a number")
    if not -limit <= value <= limit:
        raise ValueError(f"{name} {text} is outside −{limit:g}..{limit:g}")
    return value


def _site(row: dict, line: int) -> Site | InvalidSite:
    city = (row.get("city") or "").strip() or f"Row on line {line}"
    try:
        return Site(city, _coordinate(row, "latitude", 90), _coordinate(row, "longitude", 180))
    except ValueError as error:
        return InvalidSite(city, str(error))


def read_sites(path: Path) -> list[Site | InvalidSite]:
    """All rows in file order: a Site, or an InvalidSite for a row with missing or invalid coordinates."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [_site(row, reader.line_num) for row in reader]
