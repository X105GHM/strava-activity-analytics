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

class ActivityCard():
    def __init__(self, activity:Aktivitaet):
        self.activity = activity

    def _subtitle(self)->str:

        a = self.activity
        start = a.start_date.astimezone()
        parts = [f"{DisplayConfig.WEEKDAYS[start.weekday()]}, {start:%d.%m. · %H:%M}"]

        if isinstance(a, LandAktivitaet) and a.total_elevation_gain_m >0:
            parts.append(f"↗ {a.total_elevation_gain_m:.0f} m")
        if isinstance (a, RadAktivitaet) and a.average_watts is not None:
            parts.append(f"⚡ {a.average_watts:.0f} W")

        return " · ".join(parts)

    def _distance(self) -> str:

        a = self.activity
        if isinstance(a, SchwimmAktivitaet):
            return f"{a.distance_m:.0f} m"
        return f"{meter_in_kilometer(a.distance_m):.2f} km"




    def _main_metric(self)->tuple[str, str]:

        a = self.activity

        if isinstance(a,LaufAktivitaet) and a.average_pace_min_km is not None:
            return "Ø Pace", f"{formatiere_pace(a.average_pace_min_km)} /km"
        if isinstance(a,RadAktivitaet):
            return "Ø Tempo", f"{a.average_speed_km_h:.1f} km/h"
        if isinstance(a,SchwimmAktivitaet) and a.average_pace_min_100m is not None:
            return "Ø Pace", f"{formatiere_pace(a.average_pace_min_100m)} /100m"
        
        return "Ø Tempo", f"{m_s_in_km_h(a.average_speed_m_s):.1f} km/h"
    
    def render(self)->bool:

        a = self.activity

        with st.container(border=True):

            style = DisplayConfig.sport(a.sport_type)
            st.badge(style.name,icon=style.icon,color=style.color)
            st.subheader(a.name)
            st.caption(self._subtitle())
            #st.header(f"{a.name} - {a.start_date:%d.%m}")


            col1, col2, col3, col4 = st.columns(4)

            col1.caption("Distanz")
            col1.markdown(f"**{self._distance()}**")

            col2.caption("Bewegungszeit")
            col2.markdown(f"**{formatiere_dauer(a.moving_time_s) or '–'}**")

            col3.caption("Ø Puls")
            if a.average_heartrate_bpm is None:
                col3.markdown("**–**")
            else:
                col3.markdown(f"**{a.average_heartrate_bpm:.0f} bpm**")

            label, value = self._main_metric()
            col4.caption(label)
            col4.markdown(f"**{value}**")

            clicked = st.button("weitere Details anzeigen",key=f"btn_{a.activity_id}")
            return clicked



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