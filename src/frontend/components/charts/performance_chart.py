# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Chart zur Anzeige der Leistungszonen (Z1 bis Z7)
#                          einer Aktivität auf Basis von leistungszonen.py.
#   Datei:                 performance_chart.py
# =====================================================

import plotly.express as px
import pandas as pd
import streamlit as st

from src.Backend.analyse.leistungszonen import berechne_leistungszonen_aktivitaet
from src.frontend.components.charts.base_chart import Chart
from src.Backend.modelle.datenmodell import Aktivitaet

ZONE_COLORS = ["#FECACA", "#FCA5A5", "#F87171", "#EF4444", "#DC2626", "#B91C1C", "#7F1D1D"]

class PerformanceChart(Chart):
    def __init__(self,activity:Aktivitaet, ftp:float=250)-> None:
        self.result = berechne_leistungszonen_aktivitaet(activity,ftp)
        super().__init__(pd.DataFrame(self.result.als_tabelle()))
    
    def render(self) -> None:

        if self.result.hat_daten:
            st.subheader("Leistungszonen")
            fig = px.bar(self.dataframe,
                x="Prozent",
                y="Zone",
                orientation="h",
                text="Prozent",
                color="Zone",
                color_discrete_sequence=ZONE_COLORS,
                hover_data=["Bezeichnung", "Zeit"]
            )
            st.plotly_chart(fig)
        else:
            st.info(self.result.hinweis)

