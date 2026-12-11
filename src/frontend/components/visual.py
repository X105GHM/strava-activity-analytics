# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      10.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Frontend Entwurf -> wird danach in div .py aufgeteilt
#   Datei:                 visual.py
# =====================================================


import streamlit as st
import pandas as pd
import plotly.express as px


from src.Backend.modelle.datenmodell import Aktivitaet, LandAktivitaet, LaufAktivitaet, RadAktivitaet, SchwimmAktivitaet
from src.Backend.datenzugriff.aktivitaeten_service import lade_aktivitaeten, lade_aktivitaet_mit_messpunkten
from src.Backend.helper.einheiten import formatiere_pace, m_s_in_km_h, formatiere_dauer, meter_in_kilometer
from src.frontend.config.felddefinitionen import FELDER, feldtitel
from src.frontend.config.display_config import DisplayConfig
from dataclasses import dataclass
from abc import ABC,abstractmethod
from src.frontend.components.charts.base_chart import Chart
from src.frontend.components.charts.metric_chart import MetricChart
from src.frontend.components.charts.heatmap_chart import HeatmapChart
from src.frontend.components.activity_card import ActivityCard
from src.frontend.components.activity_details import ActivityDetails






class ActivityFeed():
    def __init__(self,page_size: int = 10):
        self.page_size = page_size
        self.activities : list[Aktivitaet] = []
        self.next_offset = 0
        self.has_more = True
        self.selected: Aktivitaet | None = None

    def load_more(self):
        new_activities, next_offset, has_more = lade_aktivitaeten(offset=self.next_offset,limit=self.page_size)

        self.activities.extend(new_activities)
        self.next_offset = next_offset
        self.has_more = has_more



if __name__ == "__main__":

    st.set_page_config(layout="wide") #later in app.py
    st.title("🏃 Strava Aktivitäten")
    left, right = st.columns([1, 2]) 

    if "feed" not in st.session_state:
        st.session_state.feed = ActivityFeed(page_size=10)
        st.session_state.feed.load_more()

    feed: ActivityFeed = st.session_state.feed
    
    with left:

        for activity in feed.activities:
        
            card = ActivityCard(activity)

            if card.render():  

                lade_aktivitaet_mit_messpunkten(activity) #no return. working directly on the objekt
                feed.selected = activity

        if feed.has_more:
            st.button("Weitere Aktivitäten laden",on_click=feed.load_more,type="primary",width="stretch")

    with right:

        if feed.selected is not None:
            detail = ActivityDetails(feed.selected)
            detail.render()
        else:
            st.info("Wähle eine Aktivität aus")