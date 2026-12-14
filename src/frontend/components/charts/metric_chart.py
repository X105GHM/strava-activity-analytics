"""Liniendiagramm der Messwerte über die Zeit."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Liniendiagramm der Messwerte über die Zeit.
#                          Die angezeigten Werte sind per Pills auswählbar.
#   Datei:                 metric_chart.py
# =====================================================
import plotly.express as px
import streamlit as st

from src.frontend.components.charts.base_chart import Chart
from src.frontend.config.display_config import DisplayConfig


class MetricChart(Chart):
    """Zeitlicher Verlauf der ausgewählten Messgrößen."""

    def _get_available_items(self) -> list[str]:

        available: list[str] = []
        for element in DisplayConfig.METRICS:
            if self._has_values(element):
                available.append(element)

        return available

    def render(self) -> None:
        options = self._get_available_items()

        if not options:
            st.info("Keine Messwerte vorhanden")
            return

        activity_id = self.dataframe["activity_id"].iloc[0]

        selected = st.pills(
            "Verfügbare Werte",
            options=options,
            selection_mode="multi",
            format_func=DisplayConfig.pill_label,
            default=[options[0]],
            key=f"metrics_{activity_id}",
        )

        fig = px.line(self.dataframe, x="elapsed_seconds", y=selected, labels={"elapsed_seconds": "Zeit in s"})

        fig.update_xaxes(rangeslider_visible=True)

        st.plotly_chart(fig)
