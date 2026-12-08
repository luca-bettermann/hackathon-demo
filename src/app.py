"""Streamlit dashboard: how cold it gets at each site during working hours, next 3 days."""
import os
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

from plot import temperature_chart
from sites import InvalidSite, Site, read_sites
from weather import expander_title, fetch_forecast, working_hours_lows

DEFAULT_SITES_FILE = Path(__file__).resolve().parent.parent / "data" / "sites.csv"
SITES_FILE = Path(os.environ.get("COLD_SITES_FILE", DEFAULT_SITES_FILE))

FORECAST_TTL_SECONDS = 3600


@st.cache_data(ttl=FORECAST_TTL_SECONDS, show_spinner="Fetching the forecast from Open-Meteo…")
def load_forecast(sites: tuple) -> tuple[list[dict], datetime]:
    """The forecast for `sites` and when it was fetched; reused for an hour."""
    return fetch_forecast(sites), datetime.now().astimezone()


st.set_page_config(page_title="Cold sites", page_icon="🌡️")
st.title("Working-hours lows at our sites")
st.caption("Lowest temperature between 08:00 and 19:00 local time, today and the next 2 days. Live data from Open-Meteo.")

sites = read_sites(SITES_FILE)
valid_sites = tuple(site for site in sites if isinstance(site, Site))
forecast_by_site = {}
if valid_sites:
    try:
        forecasts, fetched_at = load_forecast(valid_sites)
    except requests.RequestException:
        st.error("Could not get the forecast from Open-Meteo, so no site can be shown. Try again later.")
        st.stop()
    forecast_by_site = dict(zip(valid_sites, forecasts))
    st.caption(f"Forecast fetched at {fetched_at:%Y-%m-%d %H:%M %Z}.")

for site in sites:
    if isinstance(site, InvalidSite):
        st.error(f"{site.city}: not shown, because its {site.reason}. Fix this row in the site list.")
        continue
    forecast = forecast_by_site[site]
    with st.expander(expander_title(site.city, working_hours_lows(forecast))):
        st.write(site.city)
        st.altair_chart(temperature_chart(forecast), width="stretch")
