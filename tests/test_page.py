"""The page, run through Streamlit's AppTest; only the network (requests.get) is replaced."""
import copy
import json
from pathlib import Path

import pytest
import requests
import streamlit as st
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "src" / "app.py")
FIXTURES = Path(__file__).parent / "fixtures"
SAVED = json.loads((FIXTURES / "open_meteo_two_sites.json").read_text(encoding="utf-8"))


class FakeOpenMeteo:
    """Stands in for requests.get: one copy of a saved site response per requested site."""

    def __init__(self):
        self.calls = []

    def __call__(self, url, params=None, **kwargs):
        self.calls.append(params)
        count = len(str(params["latitude"]).split(","))
        body = [copy.deepcopy(SAVED[i % len(SAVED)]) for i in range(count)]
        response = requests.Response()
        response.status_code = 200
        response._content = json.dumps(body).encode()
        return response


@pytest.fixture(autouse=True)
def fresh_cache():
    st.cache_data.clear()
    yield
    st.cache_data.clear()


@pytest.fixture
def open_meteo(monkeypatch):
    fake = FakeOpenMeteo()
    monkeypatch.setattr(requests, "get", fake)
    return fake


def run_page():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_second_load_within_the_hour_makes_no_new_request(open_meteo):
    first = run_page()
    second = run_page()
    assert len(open_meteo.calls) == 1
    for page in (first, second):
        assert not page.exception
        assert [e.label.split(" · ")[0] for e in page.expander] == [
            "Munich", "Eindhoven", "London", "Amsterdam", "Zurich",
        ]


def test_unreachable_open_meteo_shows_one_error_and_no_crash(monkeypatch):
    def unreachable(*args, **kwargs):
        raise requests.ConnectionError("Failed to establish a new connection")

    monkeypatch.setattr(requests, "get", unreachable)
    page = run_page()
    assert not page.exception
    assert len(page.error) == 1
    assert "Open-Meteo" in page.error[0].value
    assert len(page.expander) == 0


def test_bad_coordinates_show_an_error_for_that_site_and_the_others_still_appear(
    open_meteo, monkeypatch
):
    monkeypatch.setenv("COLD_SITES_FILE", str(FIXTURES / "sites_with_bad_rows.csv"))
    page = run_page()
    assert not page.exception
    assert [e.label.split(" · ")[0] for e in page.expander] == ["Munich", "Eindhoven"]
    errors = [e.value for e in page.error]
    assert len(errors) == 5
    for city, error in zip(["Nowhere", "Typo", "NaNville", "Mars", "Farwest"], errors):
        assert city in error
    [params] = open_meteo.calls
    assert params["latitude"] == "48.1374,51.4416"
    assert params["longitude"] == "11.5755,5.4697"
