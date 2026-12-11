# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      10.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Frontend Entwurf -> wird danach in div .py aufgeteilt
#   Datei:                 visual.py
# =====================================================


import streamlit as st




from src.Backend.datenzugriff.aktivitaeten_service import lade_aktivitaeten, lade_aktivitaet_mit_messpunkten
from src.frontend.components.activity_card import ActivityCard
from src.frontend.components.activity_details import ActivityDetails
from src.frontend.state.activity_feed import ActivityFeed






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