"""The temperature plot inside each site's expander."""
from datetime import datetime, time
from typing import NamedTuple

import altair as alt
import pandas as pd

from weather import WORK_END_HOUR, WORK_START_HOUR, format_temp, working_hours_lows


class PlotData(NamedTuple):
    line: list[dict]  # every hourly temperature: {"time": datetime, "temp": float}
    lows: list[dict]  # each day's working-hours low, at its first hour


def _in_working_hours(moment: datetime) -> bool:
    return WORK_START_HOUR <= moment.hour <= WORK_END_HOUR


def plot_data(location: dict) -> PlotData:
    """What the plot draws for one site's Open-Meteo response (local time)."""
    hourly = location["hourly"]
    line = [
        {"time": datetime.fromisoformat(stamp), "temp": temp}
        for stamp, temp in zip(hourly["time"], hourly["temperature_2m"])
    ]
    lows = [
        next(
            p for p in line
            if p["time"].date() == day and _in_working_hours(p["time"]) and p["temp"] == low
        )
        for day, low in working_hours_lows(location)
    ]
    return PlotData(line, lows)


def temperature_chart(location: dict) -> alt.LayerChart:
    """All hourly temperatures as one line, working hours shaded, daily lows marked, 0 °C rule."""
    data = plot_data(location)
    days = sorted({p["time"].date() for p in data.line})
    bands = pd.DataFrame(
        {
            "start": datetime.combine(day, time(WORK_START_HOUR)),
            "end": datetime.combine(day, time(WORK_END_HOUR)),
        }
        for day in days
    )
    x = alt.X("time:T", title=None, axis=alt.Axis(format="%a %H:%M"))
    y = alt.Y("temp:Q", title="°C")

    shading = alt.Chart(bands).mark_rect(color="#f2c14e", opacity=0.18).encode(
        x=alt.X("start:T"), x2="end:T"
    )
    zero = alt.Chart(pd.DataFrame({"temp": [0]})).mark_rule(
        color="#1f6feb", strokeDash=[4, 3], strokeWidth=1.5
    ).encode(y="temp:Q")
    line = alt.Chart(pd.DataFrame(data.line)).mark_line(color="#555555").encode(
        x=x, y=y, tooltip=[alt.Tooltip("time:T", format="%a %H:%M"), "temp:Q"]
    )
    lows = alt.Chart(pd.DataFrame(data.lows)).mark_point(
        filled=True, size=80, color="#d62728"
    ).encode(x=x, y=y, tooltip=[alt.Tooltip("time:T", format="%a %H:%M", title="low at"), "temp:Q"])
    # Labelled as in the expander title: whole °C.
    low_labels = pd.DataFrame(data.lows).assign(label=lambda d: d["temp"].map(format_temp))
    labels = alt.Chart(low_labels).mark_text(
        dy=-12, color="#d62728", fontWeight="bold"
    ).encode(x=x, y=y, text="label:N")
    return alt.layer(shading, zero, line, lows, labels).properties(height=260)
