import streamlit as st
import pandas as pd
import plotly.express as px #install pip install -r requirements.txt (plotly-express==0.4.1)


from src.Backend.datenmodell import Aktivitaet, LaufAktivitaet, RadAktivitaet, SchwimmAktivitaet
from src.Backend.aktivitaeten_service import lade_aktivitaeten, lade_aktivitaet_mit_messpunkten
from dataclasses import dataclass



@dataclass (frozen=True)
class Metric:
    label: str
    emoji: str
    color: str





class ActivityCard():
    def __init__(self, activity:Aktivitaet):
        self.activity = activity
    
    def render(self)->bool:

        a = self.activity

        with st.container(border=True):

            icon = self.ICONS.get(a.sport_type,"🏅")
            color= self.COLORS.get(a.sport_type,"grey")
            sport_name = self.SPORT_NAMES.get(a.sport_type,"-")

            st.badge(sport_name,icon=icon,color=color)
            st.header(f"{a.name} - {a.start_date:%d.%m}")
            #st.subheader(f"{icon} :{color}[{a.name} {a.start_date:%d.%m}]")
            #st.caption(f"{a.sport_type} · {a.start_date:%d.%m.%Y %H:%M}")

            col1, col2, col3 = st.columns(3)
            col1.metric("Distanz", f"{a.distance_m / 1000:.2f} km")
            col2.metric("Bewegungszeit", f"{a.moving_time_s // 60} min")

            if a.average_heartrate_bpm is None:
                col3.metric("Ø Puls", "–")
            else:
                col3.metric("Ø Puls", f"{a.average_heartrate_bpm:.0f} bpm")


            # Achtung: st.button macht zwei Dinge auf einmal:
            # 1. Zeichnet den Button. Der Key "btn_<activity_id>" macht ihn eindeutig,
            #    damit Streamlit ihn bei jedem Rerun wiedererkennt.
            # 2. Gibt zurück, ob er geklickt wurde: True nur in dem Durchlauf,
            #    den der Klick ausgelöst hat, sonst False.
            return st.button("weitere Details anzeigen",key=f"btn_{a.activity_id}")


    ICONS = {
        "Run": "🏃",
        "Ride": "🚴",
        "Swim": "🏊",
        "Hike": "🥾",
        "Walk": "🚶"
    }

    SPORT_NAMES = {
        "Run": "Laufen",
        "Ride": "Fahrradfahren",
        "Swim": "Schwimmen",
        "Hike": "Wandern",
        "Walk": "Gehen"
    }

    COLORS = {
        "Run": "yellow",
        "Ride": "green",
        "Swim": "red",
        "Hike": "violet",
        "Walk": "blue"
    }

class ActivityDetails:
    def __init__(self, activity:Aktivitaet):
        self.activity = activity


    def render(self) ->None:
        a = self.activity
        st.header(a.name)
        st.caption(f"{a.start_date:%d.%m.%Y %H:%M}")
        #st.write(f"{len(a.messpunkte)} Messpunkte")

        df = pd.DataFrame(a.messpunkte)

    
        MetricChart(df).render()


        if isinstance(a,LaufAktivitaet|RadAktivitaet): #nur testweise hier
            #df = pd.DataFrame(a.messpunkte)

            
            fig_hm = px.density_heatmap(
                df,
                x="watts",
                y="heartrate_bpm",
                color_continuous_scale="Viridis",
                nbinsx=80,
                nbinsy= 80,
                labels={
                    "watts": "Leistung in W",
                    "heartrate_bpm": "Herzfrequenz in bpm",
                    "count": "Anzahl Messpunkte"
                },
                title="Verteilung von Leistung und Herzfrequenz",
                height=600,
                width=600
            )


            st.plotly_chart(fig_hm)  


        else:
            st.write("Heatmap nicht verfügbar")

class MetricChart():

    METRICS ={
        "watts": Metric(label="Leistung",emoji="🟠",color="orange"),
        "cadence": Metric(label="Kadenz",emoji="🔴",color="red"),
        "speed_m_s": Metric(label="Geschwindigkeit",emoji="🔵",color="blue")
    }

    def __init__(self,dataframe:pd.DataFrame):
        self.dataframe = dataframe


    def _getAvailableItems(self) ->list[str]:
        df = self.dataframe

        hasValues = df.notna().any()
        columns = df.columns[hasValues]

        available : list[str]=[]
        for element in self.METRICS:
            if element in columns:
                available.append(element)

        return available

    def _label(self,column:str)->str:
        return f"{self.METRICS[column].emoji}{self.METRICS[column].label} "


    def render(self) -> None:
        options = self._getAvailableItems()

        if not options:
            st.info("Keine Messwerte vorhanden")
            return

        activity_id = self.dataframe["activity_id"].iloc[0]

        selected =  st.pills(
            "Verfügbare Werte",
            options=options,
            selection_mode="multi",
            format_func=self._label,
            default=[options[0]],
            key=f"metrics_{activity_id}") 
            
            #achtung format_func - > modify the display of the options. It receives the raw option 
            # as an argument and should output the label to be shown for that option. 


        fig = px.line(
            self.dataframe,
            x="elapsed_seconds",
            y=selected,
            labels={
                "elapsed_seconds": "Zeit in s"
            }
        )    
                
        fig.update_xaxes(
                rangeslider_visible = True
            )

        st.plotly_chart(fig)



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

    st.set_page_config(layout="wide") #später in der hauptdatei einfügen
    st.title("🏃 Strava Aktivitäten")
    #columns = st.columns(2)
    left, right = st.columns([1, 2]) 

    if "feed" not in st.session_state:
        st.session_state.feed = ActivityFeed(page_size=10)
        st.session_state.feed.load_more()

    feed = st.session_state.feed
    

#    for index, activity in enumerate(feed.activities):
#        with columns[left]:
#            card = ActivityCard(activity)
#            #card.render()

#            if card.render():
#                lade_aktivitaet_mit_messpunkten(activity)
#                st.session_state.feed.selected = activity


    with left:

        for activity in feed.activities:
        
            card = ActivityCard(activity)
            #card.render()

            # Bei jedem Durchlauf (mit oder ohne Klick):
            #   Jeder Button bekommt einen Key "btn_<activity_id>",
            #   daran erkennt Streamlit ihn wieder.
            #   Bei einem Klick:
            #   Das Skript startet von oben neu, alle activity cards werden erneut durchlaufen.
            #   st.button (in render) gibt nur beim geklickten Button True zurück,
            #   und nur in diesem einen Durchlauf. Alle anderen: False.

            if card.render():  

                lade_aktivitaet_mit_messpunkten(activity) #keine rückgabe der fkt da direkt auf dem objekt gearbeitet wird
                feed.selected = activity

        if feed.has_more:
            st.button("Weiter Aktivitäten laden",on_click=feed.load_more,type="primary",use_container_width=True)

    with right:

        if feed.selected is not None:
            detail = ActivityDetails(feed.selected)
            detail.render()
        else:
            st.info("Wähle eine Aktivität aus")









    #selected = ActivityList(activities)

#    for activity in activities:
#        card = ActivityCard(activity)
#        card.render()



#        plot1 = px.density_heatmap
#        st.plotly_chart


# aktuell nicht in benutzung
#class ActivityList():
#    def __init__(self,activities:list[Aktivitaet]):
#        self.activities = activities
#
#    def _label(self, activity: Aktivitaet) -> str:
#        return f"{activity.start_date:%d.%m.%Y} · {activity.name}" 
#
#    def render(self) -> Aktivitaet:
#        return st.selectbox("Aktivität auswählen", options=self.activities,format_func=self._label)
