"""The site list: data/sites.csv with columns city, latitude, longitude."""
import csv
from pathlib import Path
from typing import NamedTuple


class Site(NamedTuple):
    city: str
    latitude: float
    longitude: float


def read_sites(path: Path) -> list[Site]:
    """All sites in file order."""
    with open(path, encoding="utf-8", newline="") as f:
        return [
            Site(row["city"].strip(), float(row["latitude"]), float(row["longitude"]))
            for row in csv.DictReader(f)
        ]
