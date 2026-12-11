# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Detailansicht einer ausgewählten Aktivität
#                          mit Messwert-Diagramm und Heatmap.
#   Datei:                 activity_details.py
# =====================================================

import streamlit as st
import pandas as pd

from src.Backend.modelle.datenmodell import Aktivitaet
from src.frontend.components.charts.metric_chart import MetricChart
from src.frontend.components.charts.heatmap_chart import HeatmapChart


class ActivityDetails:
    def __init__(self, activity:Aktivitaet):
        self.activity = activity


    def render(self) ->None:
        a = self.activity
        st.header(a.name)
        st.caption(f"{a.start_date:%d.%m.%Y %H:%M}")

        df = pd.DataFrame(a.messpunkte)

        MetricChart(df).render()
        HeatmapChart(df).render()
