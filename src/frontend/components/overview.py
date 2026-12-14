"""Übersicht der ausgewählten Aktivitätskennzahlen."""

import streamlit as st

overview_labels = {
    "distance_m": "Distanz (m)",
    "moving_time_s": "Bewegungszeit (s)",
    "total_elevation_gain_m": "Höhenmeter (m)",
    "average_speed_m_s": "avg. Geschwindigkeit (m/s)",
    "average_heartrate": " avg. Herzfrequenz (bpm)",
    "average_watts": "avg. Watt (W)",
}
overview_units = {
    "distance_m": "m",
    "moving_time_s": "s",
    "total_elevation_gain_m": "m",
    "average_speed_m_s": "m/s",
    "average_heartrate": "bpm",
    "average_watts": "W",
}


def show_overview(selected_metrics, overview_data):
    """Zeigt die ausgewählten Kennzahlen in Spalten an."""
    for start in range(0, len(selected_metrics), 3):
        row_metrics = selected_metrics[start : start + 3]
        columns = st.columns(3)

        for column, metric in zip(columns, row_metrics):
            with column:
                st.caption(overview_labels.get(metric, metric))
                value = overview_data.get(metric)
                unit = overview_units.get(metric, "")
                if value is None:
                    st.write("-")
                else:
                    st.write(f"{value:.0f} {unit}".strip())


# columns mithilfe von KI erstellt, um eine bessere Ansicht zu erhalten
# (Passende Ausgabe zu den Ausgewähten Kennzahlen und der Bildschirmgröße)
