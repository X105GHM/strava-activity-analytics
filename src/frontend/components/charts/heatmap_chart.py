"""Heatmap zur Verteilung von Leistung und."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Heatmap zur Verteilung von Leistung und
#                          Herzfrequenz über alle Messpunkte.
#   Datei:                 heatmap_chart.py
# =====================================================

import plotly.express as px
import streamlit as st

from src.frontend.components.charts.base_chart import Chart


class HeatmapChart(Chart):
    """Kartendarstellung der Messpunkte."""

    def render(self) -> None:

        if not (self._has_values("watts") and self._has_values("heartrate_bpm")):
            st.info("Keine Heatmap verfügbar")
            return

        fig_hm = px.density_heatmap(
            self.dataframe,
            x="watts",
            y="heartrate_bpm",
            color_continuous_scale="Viridis",
            nbinsx=80,
            nbinsy=80,
            labels={"watts": "Leistung in W", "heartrate_bpm": "Herzfrequenz in bpm", "count": "Anzahl Messpunkte"},
            title="Verteilung von Leistung und Herzfrequenz",
            height=600,
            width=600,
        )

        st.plotly_chart(fig_hm)
