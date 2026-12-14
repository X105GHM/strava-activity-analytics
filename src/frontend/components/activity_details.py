"""Detailansicht einer ausgewählten Aktivität."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Detailansicht einer ausgewählten Aktivität
#                          mit Messwert-Diagramm und Heatmap.
#   Datei:                 activity_details.py
# =====================================================

import pandas as pd
import streamlit as st

from src.Backend.modelle.datenmodell import Aktivitaet
from src.frontend.components.charts.heatmap_chart import HeatmapChart
from src.frontend.components.charts.metric_chart import MetricChart


class ActivityDetails:
    """Detailansicht mit Messwertdiagramm und Heatmap."""

    def __init__(self, activity: Aktivitaet):
        self.activity = activity

    def render(self) -> None:
        """Zeigt die Diagramme der gewählten Aktivität."""
        a = self.activity
        st.header(a.name)
        st.caption(f"{a.start_date:%d.%m.%Y %H:%M}")

        df = pd.DataFrame(a.messpunkte)

        MetricChart(df).render()
        HeatmapChart(df).render()
