
from __future__ import annotations

from datetime import datetime
from math import isfinite
from typing import Any, Callable

import pandas as pd
import streamlit as st

from src.Backend.aktivitaeten_service import (
    lade_aktivitaeten,
    lade_aktivitaet_mit_messpunkten,
)


# =========================================================
# KONFIGURATION
# =========================================================

PAGE_SIZE = 25

st.set_page_config(
    page_title="Strava Aktivitäten",
    layout="wide"
)

st.title("🏃 Strava Aktivitäten")
st.caption("Aktivitäten laden, auswählen und Messdaten visualisieren.")


# =========================================================
# SESSION STATE
# =========================================================

if "activities" not in st.session_state:
    st.session_state.activities = []

if "next_offset" not in st.session_state:
    st.session_state.next_offset = 0

if "has_more" not in st.session_state:
    st.session_state.has_more = True

if "selected_id" not in st.session_state:
    st.session_state.selected_id = None

if "detail_cache" not in st.session_state:
    st.session_state.detail_cache = {}


# =========================================================
# HILFSFUNKTIONEN
# =========================================================

def format_duration(seconds):
    if seconds is None:
        return "–"

    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"

    return f"{minutes}:{secs:02d}"


def format_date(value):
    if value is None:
        return "–"

    if isinstance(value, datetime):
        return value.strftime("%d.%m.%Y %H:%M")

    return str(value)


def safe_number(value):
    if value is None or isinstance(value, bool):
        return None

    try:
        number = float(value)
        return number if isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


# =========================================================
# AKTIVITÄTEN LADEN
# =========================================================

def load_first_page():

    with st.spinner("Lade erste 25 Aktivitäten ..."):

        activities, next_offset, has_more = lade_aktivitaeten(
            offset=0,
            limit=PAGE_SIZE
        )

    st.session_state.activities = list(activities or [])
    st.session_state.next_offset = next_offset
    st.session_state.has_more = has_more


def load_more_activities():

    with st.spinner("Lade weitere Aktivitäten ..."):

        activities, next_offset, has_more = lade_aktivitaeten(
            offset=st.session_state.next_offset,
            limit=PAGE_SIZE
        )

    st.session_state.activities.extend(activities or [])
    st.session_state.next_offset = next_offset
    st.session_state.has_more = has_more


# =========================================================
# DETAILS UND STREAMS LADEN
# =========================================================

def select_activity(activity):

    activity_id = activity.activity_id

    # Bereits geladene Streams wiederverwenden
    if activity_id in st.session_state.detail_cache:
        st.session_state.selected_id = activity_id
        return

    with st.spinner("Lade Aktivitätsdetails und Messpunkte ..."):

        detailed_activity = lade_aktivitaet_mit_messpunkten(
            activity
        )

    st.session_state.detail_cache[activity_id] = detailed_activity
    st.session_state.selected_id = activity_id


# =========================================================
# DIAGRAMME
# =========================================================

def create_chart(points, attribute, factor=1.0):

    rows = []

    for point in points:

        time = safe_number(
            getattr(point, "elapsed_seconds", None)
        )

        value = safe_number(
            getattr(point, attribute, None)
        )

        if time is None or value is None:
            continue

        rows.append({
            "Zeit (min)": time / 60,
            "Wert": value * factor
        })

    if not rows:
        return None

    df = pd.DataFrame(rows)

    return df.sort_values("Zeit (min)").set_index("Zeit (min)")


def show_chart(points, title, attribute, unit, factor=1.0):

    df = create_chart(points, attribute, factor)

    if df is None:
        return False

    st.markdown(f"**{title} ({unit})**")
    st.line_chart(df, height=250)

    return True


def show_activity_details(activity):

    st.divider()

    st.subheader("📊 Aktivitätsdetails")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Distanz",
        f"{activity.distance_m / 1000:.2f} km"
    )

    col2.metric(
        "Bewegungszeit",
        format_duration(activity.moving_time_s)
    )

    col3.metric(
        "Höhenmeter",
        f"{activity.total_elevation_gain_m:.0f} m"
    )

    col4.metric(
        "Ø Geschwindigkeit",
        f"{activity.average_speed_m_s * 3.6:.1f} km/h"
    )

    points = list(activity.messpunkte or [])

    st.write(f"**Anzahl Messpunkte:** {len(points)}")

    if not points:
        st.warning("Keine Messpunkte für diese Aktivität vorhanden.")
        return

    st.subheader("Messdaten")

    # Herzfrequenz
    show_chart(
        points,
        "Herzfrequenz",
        "heartrate_bpm",
        "bpm"
    )

    # Leistung
    power_data = []

    for point in points:

        watts = getattr(point, "watts", None)

        if watts is None:
            watts = getattr(point, "watts_calc", None)

        power = safe_number(watts)
        time = safe_number(
            getattr(point, "elapsed_seconds", None)
        )

        if power is not None and time is not None:
            power_data.append({
                "Zeit (min)": time / 60,
                "Leistung (W)": power
            })

    if power_data:
        power_df = pd.DataFrame(power_data)
        power_df = power_df.sort_values("Zeit (min)")
        power_df = power_df.set_index("Zeit (min)")

        st.markdown("**Leistung (W)**")
        st.line_chart(power_df, height=250)

    # Geschwindigkeit
    show_chart(
        points,
        "Geschwindigkeit",
        "speed_m_s",
        "km/h",
        factor=3.6
    )

    # Temperatur
    show_chart(
        points,
        "Temperatur",
        "°C"
    ) if False else None

    show_chart(
        points,
        "Temperatur",
        "temperature_c",
        "°C"
    )

    # Höhe
    show_chart(
        points,
        "Höhe",
        "altitude_m",
        "m"
    )

    # Kadenz
    show_chart(
        points,
        "Kadenz",
        "rpm"
    ) if False else None

    show_chart(
        points,
        "Kadenz",
        "cadence",
        "rpm"
    )

    # Distanz
    show_chart(
        points,
        "Distanz",
        "distance_m",
        "km",
        factor=0.001
    )


# =========================================================
# ERSTE SEITE LADEN
# =========================================================

if not st.session_state.activities:

    try:
        load_first_page()

    except Exception as exc:
        st.error("Fehler beim Laden der Aktivitäten.")
        st.exception(exc)
        st.stop()


# =========================================================
# AKTIVITÄTSLISTE
# =========================================================

st.subheader(
    f"Meine Aktivitäten ({len(st.session_state.activities)})"
)

st.caption(
    "Klicke auf eine Aktivität, um ihre Details und Messdaten zu öffnen."
)

# Tabellenkopf

header = st.columns([3.5, 2, 1.3, 1.3, 1.5])

header[0].markdown("**Aktivität**")
header[1].markdown("**Datum**")
header[2].markdown("**Distanz**")
header[3].markdown("**Dauer**")
header[4].markdown("**Details**")


# Alle geladenen Aktivitäten anzeigen

for index, activity in enumerate(st.session_state.activities):

    activity_id = activity.activity_id

    name = activity.name or "Unbenannte Aktivität"

    date = format_date(activity.start_date)

    distance = (
        f"{activity.distance_m / 1000:.2f} km"
        if activity.distance_m is not None
        else "–"
    )

    duration = format_duration(activity.moving_time_s)

    columns = st.columns([3.5, 2, 1.3, 1.3, 1.5])

    columns[0].write(f"**{name}**")
    columns[1].write(date)
    columns[2].write(distance)
    columns[3].write(duration)

    is_selected = st.session_state.selected_id == activity_id

    button_label = "Schließen ▲" if is_selected else "Ansehen ▼"

    if columns[4].button(
        button_label,
        key=f"activity_{activity_id}",
        use_container_width=True
    ):

        if is_selected:
            st.session_state.selected_id = None

        else:
            try:
                select_activity(activity)

            except Exception as exc:
                st.error(
                    f"Fehler beim Laden von {name}"
                )
                st.exception(exc)

        st.rerun()

    # Details direkt unter der ausgewählten Aktivität

    if is_selected:

        detailed_activity = st.session_state.detail_cache.get(
            activity_id
        )

        if detailed_activity is not None:

            st.markdown(f"### {name}")

            show_activity_details(detailed_activity)

    st.divider()


# =========================================================
# WEITERE 25 AKTIVITÄTEN LADEN
# =========================================================

if st.session_state.has_more:

    if st.button(
        "⬇ Weitere 25 Aktivitäten laden",
        type="primary",
        use_container_width=True
    ):

        try:
            load_more_activities()
            st.rerun()

        except Exception as exc:
            st.error("Weitere Aktivitäten konnten nicht geladen werden.")
            st.exception(exc)

else:

    st.success("Alle verfügbaren Aktivitäten wurden geladen.")
