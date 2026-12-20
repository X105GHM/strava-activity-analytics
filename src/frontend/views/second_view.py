import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# src zum Python-Suchpfad hinzufügen.
# Die Datei liegt unter src/frontend/views/second_view.py.
SRC_ORDNER = Path(__file__).resolve().parents[2]
if str(SRC_ORDNER) not in sys.path:
    sys.path.insert(0, str(SRC_ORDNER))

# Backend-Funktionen und -Klassen
from Backend.analyse.trainingsumfang_basis import lade_alle_aktivitaeten
from Backend.analyse.distanzauswertung import (
    berechne_monatskilometer,
    berechne_wochenkilometer,
)
from Backend.analyse.trainingszeit import berechne_wochentrainingszeit
from Backend.analyse.Wochenkilometer import WochenkilometerAnalyse


# ---------------------------------------------------------
# Einstellungen der Streamlit-Seite
# ---------------------------------------------------------
st.set_page_config(page_title="Strava Auswertung", page_icon="🏃", layout="wide")
st.title("🏃 Strava Auswertung")


# ---------------------------------------------------------
# Aktivitäten laden und Auswertungen berechnen
# ---------------------------------------------------------
# Ein gemeinsamer Stichtag sorgt dafür, dass alle Auswertungen
# denselben Zeitraum verwenden.
stichtag = datetime.now(timezone.utc)

try:
    with st.spinner("Strava-Daten werden geladen und ausgewertet..."):
        # Alle Aktivitäten nur einmal aus der Schnittstelle laden.
        aktivitaeten = lade_alle_aktivitaeten()

        # Aktuelle Woche und aktueller Monat
        wochen_distanz = berechne_wochenkilometer(
            aktivitaeten, stichtag=stichtag
        )
        monats_distanz = berechne_monatskilometer(
            aktivitaeten, stichtag=stichtag
        )
        wochen_zeit = berechne_wochentrainingszeit(
            aktivitaeten, stichtag=stichtag
        )

        # Verlauf der letzten zwölf Kalenderwochen.
        # Die Analyseklasse liefert die Kilometer je Sportart und Woche.
        end_datum = stichtag.date()
        start_datum = end_datum - timedelta(weeks=11)
        wochen_verlauf = WochenkilometerAnalyse(
            aktivitaeten=aktivitaeten,
            start_datum=start_datum,
            end_datum=end_datum,
        ).auswerten()

except Exception as fehler:
    st.error(f"Die Strava-Daten konnten nicht geladen oder ausgewertet werden: {fehler}")
    st.stop()

if not aktivitaeten:
    st.info("Es wurden keine Aktivitäten gefunden. Die Auswertungen zeigen deshalb 0 km bzw. 0 Minuten.")


# ---------------------------------------------------------
# Wochenziele einstellen
# ---------------------------------------------------------
with st.expander("⚙️ Wochenziele einstellen"):
    col1, col2, col3 = st.columns(3)

    with col1:
        rad_ziel = st.number_input(
            "Wochenziel Radfahren (km)", min_value=1, value=200, step=10
        )
    with col2:
        lauf_ziel = st.number_input(
            "Wochenziel Laufen (km)", min_value=1, value=20, step=1
        )
    with col3:
        schwimm_ziel = st.number_input(
            "Wochenziel Schwimmen (km)", min_value=1, value=5, step=1
        )

# ---------------------------------------------------------
# Fortschritt gegenüber den Wochenzielen berechnen
# ---------------------------------------------------------
rad_fortschritt_woche = wochen_distanz.rad_km / rad_ziel
lauf_fortschritt_woche = wochen_distanz.laufen_km / lauf_ziel
schwimm_fortschritt_woche = wochen_distanz.schwimmen_km / schwimm_ziel

# Monatsziel wie bisher: Wochenziel mal vier.
rad_fortschritt_monat = monats_distanz.rad_km / (rad_ziel * 4)
lauf_fortschritt_monat = monats_distanz.laufen_km / (lauf_ziel * 4)
schwimm_fortschritt_monat = monats_distanz.schwimmen_km / (schwimm_ziel * 4)


# ---------------------------------------------------------
# Trainingszeit dieser Woche
# ---------------------------------------------------------
with st.container(border=True):
    st.header("Trainingszeit dieser Woche")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Gesamt", wochen_zeit.gesamt_formatiert)
    col2.metric("Radfahren", wochen_zeit.rad_formatiert)
    col3.metric("Laufen", wochen_zeit.laufen_formatiert)
    col4.metric("Schwimmen", wochen_zeit.schwimmen_formatiert)


# ---------------------------------------------------------
# Funktion für einen einzelnen Zielbalken
# ---------------------------------------------------------
def zeige_zielbalken(km, fortschritt, titel, farbe, bereich):
    """Zeigt Kilometer und Zielerreichung als vertikalen Plotly-Balken."""

    # Den gezeichneten Balken auf 100 % begrenzen.
    # Die Beschriftung zeigt weiterhin den tatsächlichen Fortschritt.
    balken_hoehe = min(max(fortschritt * 100, 0), 100)

    fig = go.Figure()

    # Grauer Hintergrundbalken für 100 %
    fig.add_trace(
        go.Bar(
            x=[0],
            y=[100],
            width=0.6,
            marker=dict(
                color="rgba(128, 128, 128, 0.22)",
                cornerradius=10,
            ),
            hoverinfo="skip",
        )
    )

    # Farbiger Balken für den erreichten Fortschritt
    fig.add_trace(
        go.Bar(
            x=[0],
            y=[balken_hoehe],
            width=0.6,
            marker=dict(
                color=farbe,
                cornerradius=10,
            ),
            hoverinfo="skip",
        )
    )

    fig.update_layout(
        barmode="overlay",
        height=420,
        margin=dict(l=10, r=10, t=35, b=65),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis=dict(visible=False, range=[-0.5, 0.5]),
        yaxis=dict(visible=False, range=[-25, 115]),
    )

    # Kilometer oberhalb des Balkens
    fig.add_annotation(
        x=0,
        y=108,
        text=f"<b>{km:g} km</b>",
        showarrow=False,
        font=dict(size=19, color="white"),
    )

    # Sportart unterhalb des Balkens
    fig.add_annotation(
        x=0,
        y=-8,
        text=f"<b>{titel}</b>",
        showarrow=False,
        font=dict(size=18, color="white"),
    )

    # Prozentualer Fortschritt
    fig.add_annotation(
        x=0,
        y=-18,
        text=f"<b>{fortschritt * 100:.0f}% erreicht</b>",
        showarrow=False,
        font=dict(size=14, color=farbe),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key=f"zielbalken_{bereich}_{titel}",
    )


# ---------------------------------------------------------
# Wochenübersicht
# ---------------------------------------------------------
with st.container(border=True):
    st.header("Wochenübersicht")

    col1, col2, col3 = st.columns(3)

    with col1:
        zeige_zielbalken(
            wochen_distanz.rad_km,
            rad_fortschritt_woche,
            "Rad",
            "rgb(76, 102, 121)",
            "woche",
        )

    with col2:
        zeige_zielbalken(
            wochen_distanz.laufen_km,
            lauf_fortschritt_woche,
            "Laufen",
            "rgb(76, 102, 121)",
            "woche",
        )

    with col3:
        zeige_zielbalken(
            wochen_distanz.schwimmen_km,
            schwimm_fortschritt_woche,
            "Schwimmen",
            "rgb(76, 102, 121)",
            "woche",
        )


# ---------------------------------------------------------
# Monatsübersicht
# ---------------------------------------------------------
with st.container(border=True):
    st.header("Monatsübersicht")

    col1, col2, col3 = st.columns(3)

    with col1:
        zeige_zielbalken(
            monats_distanz.rad_km,
            rad_fortschritt_monat,
            "Rad",
            "rgb(91, 128, 112)",
            "monat",
        )

    with col2:
        zeige_zielbalken(
            monats_distanz.laufen_km,
            lauf_fortschritt_monat,
            "Laufen",
            "rgb(91, 128, 112)",
            "monat",
        )

    with col3:
        zeige_zielbalken(
            monats_distanz.schwimmen_km,
            schwimm_fortschritt_monat,
            "Schwimmen",
            "rgb(91, 128, 112)",
            "monat",
        )


# ---------------------------------------------------------
# Trainingsumfang der letzten zwölf Wochen
# ---------------------------------------------------------
with st.container(border=True):
    st.header("Trainingsumfang der letzten zwölf Wochen")

    sportart = st.selectbox(
        "Sportart auswählen",
        ["Rad", "Laufen", "Schwimmen"],
    )

    # Passende Wochenwerte aus dem Ergebnisobjekt auswählen.
    wochenwerte = {
        "Rad": wochen_verlauf.wk_rad,
        "Laufen": wochen_verlauf.wk_lauf,
        "Schwimmen": wochen_verlauf.wk_schwimm,
    }

    daten_verlauf = {
        "Woche": [
            woche.strftime("%d.%m.")
            for woche in wochen_verlauf.wochen_starts
        ],
        "Kilometer": wochenwerte[sportart],
    }

    fig = px.bar(
        daten_verlauf,
        x="Woche",
        y="Kilometer",
        title=f"{sportart}kilometer der letzten zwölf Wochen",
    )

    fig.update_traces(marker_color="#4C6679")
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        showlegend=False,
        xaxis_title="Woche",
        yaxis_title="Kilometer",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )
