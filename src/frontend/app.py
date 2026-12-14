"""Streamlit-Einstiegspunkt mit Seitennavigation."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Einstiegspunkt der Streamlit-App. Setzt die
#                          Seiteneinstellungen, steuert die Navigation
#                          zwischen den Seiten und zeigt den Footer.
#   Start:                 python -m streamlit run src/frontend/app.py
#   Datei:                 app.py
# =====================================================


import streamlit as st

from src.frontend.components.footer import show_footer
from src.frontend.views.activities_view import show_activities_view

if __name__ == "__main__":

    st.set_page_config(page_title="Strava Activity Analytics", layout="wide")

    navigation = st.navigation(
        [
            st.Page(show_activities_view, title="Aktivitäten", icon="🏃", default=True),
        ]
    )
    navigation.run()

    show_footer()
