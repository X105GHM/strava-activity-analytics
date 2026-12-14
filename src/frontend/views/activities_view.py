"""Seite "Aktivitäten": links die Liste der."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Seite "Aktivitäten": links die Liste der
#                          Aktivitäten als Karten, rechts die Details
#                          der ausgewählten Aktivität.
#   Datei:                 activities_view.py
# =====================================================

import streamlit as st

from src.Backend.schnittstelle.interface import daten
from src.frontend.components.activity_card import ActivityCard
from src.frontend.components.activity_details import ActivityDetails
from src.frontend.state.activity_feed import ActivityFeed


def show_activities_view() -> None:
    """Zeigt Aktivitätsliste und Details der ausgewählten Karte."""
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

                daten.aktivitaet(activity.activity_id, mit_details=True)
                daten.messpunkte(activity.activity_id)
                feed.selected = activity

        if feed.has_more:
            st.button("Weitere Aktivitäten laden", on_click=feed.load_more, type="primary", width="stretch")

    with right:

        if feed.selected is not None:
            detail = ActivityDetails(feed.selected)
            detail.render()
        else:
            st.info("Wähle eine Aktivität aus")
