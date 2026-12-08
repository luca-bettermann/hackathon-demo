# Index

## Mission or project

We build a Streamlit dashboard that shows construction site managers how cold it gets at each of their sites across Europe during working hours over the next 3 days.

- **Sites** are a list in `data/sites.csv`: city, latitude, longitude, entered by hand.
- **Site list task:** one task in Linear is about filling `data/sites.csv` with the cities and their latitude and longitude. A person does it by hand; no code.
- **Weather** comes live from Open-Meteo's forecast API (no key): hourly temperature in °C, in each site's local time.
- **Expander** are the main styling element in streamlit, each location gets one. Inside the expander, show the city name and a plot of the temperature over the next 3 days.
- **Stack:** Python 3.12 in a `uv` setup, Streamlit, run locally; Open-Meteo and Streamlit conventions in [[open-meteo-and-streamlit]].

The project is done when a site manager runs the dashboard locally and sees, for every site in the list, the lowest working-hours temperature (8am - 7pm local time) for each of the next 3 days, all from live Open-Meteo data.

## Pages

<!-- One line per page, added by promote: [[Page name]]: what it holds. -->

- [[open-meteo-and-streamlit]]: the weather request, how the working-hours low is computed, how the dashboard shows it, and the decisions behind them.
- [[site-list]]: the format and current contents of `data/sites.csv`, and why the sites are what they are.
