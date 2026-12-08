"""Streamlit dashboard: how cold it gets at each site during working hours, next 3 days."""
from pathlib import Path

import streamlit as st

from plot import temperature_chart
from sites import read_sites
from weather import expander_title, fetch_forecast, working_hours_lows

SITES_FILE = Path(__file__).resolve().parent.parent / "data" / "sites.csv"

st.set_page_config(page_title="Cold sites", page_icon="🌡️")
st.title("Working-hours lows at our sites")
st.caption("Lowest temperature between 08:00 and 19:00 local time, today and the next 2 days. Live data from Open-Meteo.")

sites = read_sites(SITES_FILE)
forecasts = fetch_forecast(sites)

for site, forecast in zip(sites, forecasts):
    with st.expander(expander_title(site.city, working_hours_lows(forecast))):
        st.write(site.city)
        st.altair_chart(temperature_chart(forecast), width="stretch")
