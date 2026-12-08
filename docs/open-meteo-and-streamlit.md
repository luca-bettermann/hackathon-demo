# Open-Meteo and Streamlit

How the dashboard gets its weather and shows it. Sites come from the [[site-list]].

## Weather request

- **One request for all sites** to Open-Meteo's forecast API (no key): `latitude` and `longitude` as comma-separated lists, `hourly=temperature_2m`, `timezone=auto`, `forecast_days=3`.
- With several coordinates the response is a JSON list, one object per site, in request order.
- `timezone=auto` puts each site's `hourly.time` in its own local time. `forecast_days=3` gives 72 values per site, from 00:00 today to 23:00 the day after tomorrow, in °C.
- Code: `src/weather.py` (`fetch_forecast`), merged in [`98adeb6`](https://github.com/luca-bettermann/hackathon-demo/commit/98adeb6).

## Working-hours low

The number the dashboard is about: per site and local calendar day, the lowest `temperature_2m` from 08:00 to 19:00, both included (12 hourly values). Days are today plus the next 2. Code: `working_hours_lows` in `src/weather.py`.

## Display

- `uv run streamlit run src/app.py` from the repository root; tests with `uv run pytest`.
- One expander per site, in site-list order, titled with the city and its three lows: `Munich · Tue −4 °C · Wed 0 °C · Thu 4 °C`.
- Temperatures are whole °C with a true minus sign (`−`), never `−0`; weekdays are English abbreviations of each site's local date.

## Decisions

- **Air temperature 2 m above ground** (`temperature_2m`), as the mission says. Ruled out: "feels like" temperature with wind chill.
- **Working hours 08:00–19:00, both ends included.** Ruled out: ending at 18:00 (11 values).
- **Today plus 2 days, in local time,** because that is exactly what Open-Meteo returns. Today's window is shown in full even when part of it has passed. Ruled out: starting tomorrow.
- **Lows in the expander title**, so a manager sees every site with all expanders closed. Ruled out: a city-only title with the lows inside.
- **Rounding half away from zero** (−2.5 → −3): below zero this shows the colder value, the safe side for frost. Ruled out: Python's `round`, which rounds halves to even (−2.5 → −2).
- **One request for all sites**, reused for 1 hour, with errors shown instead of a crash. The single request is built; caching and error handling are still open work. Ruled out: one request per site.
- **Tests never call the live API**: they use a saved response in `tests/fixtures/`; the live page is checked with a screenshot.
