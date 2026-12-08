"""Reading the site list."""
from pathlib import Path

from sites import Site, read_sites

SAMPLE = Path(__file__).parent / "fixtures" / "sites_sample.csv"


def test_reads_utf8_names_in_file_order():
    assert read_sites(SAMPLE) == [
        Site("München", 48.1374, 11.5755),
        Site("Zürich", 47.3769, 8.5417),
        Site("London", 51.5072, -0.1276),
    ]
