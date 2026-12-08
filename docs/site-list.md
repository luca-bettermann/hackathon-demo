# Site list

The construction sites the dashboard covers, kept by hand in `data/sites.csv`. Read by `src/sites.py`; its weather is described in [[open-meteo-and-streamlit]].

- **Format:** header `city,latitude,longitude`, coordinates in decimal degrees, UTF-8, one row per site. The dashboard shows sites in file order.
- **Current sites:** Munich, Eindhoven, London, Amsterdam, Zurich, added in [`111110b`](https://github.com/luca-bettermann/hackathon-demo/commit/111110b).

## Decisions

- **Europe only.** Singapore was proposed and dropped, because the mission is about sites across Europe. Ruled out: widening the scope beyond Europe.
- **City-centre coordinates**, rounded to 4 decimals, because only city names were given. Exact site addresses would need real site coordinates.
- **English names in plain ASCII** ("Munich", "Zurich"). The code reads UTF-8, so names like München also work.
