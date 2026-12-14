"""Streamlit-Übungen mit Trainings- und Gehaltsdaten."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Spike.Nils.playground.Übung_1 import zeige_trainingsauswertung  # pylint: disable=wrong-import-position

st.title("Gehaltsvergleich im Koordinatensytem")


zeige_trainingsauswertung()

daten = {
    "Name": ["Anna", "Ben", "Clara", "David", "Elena"],
    "Abteilung": ["Vertrieb", "Marketing", "IT", "Finanzen", "HR"],
    "Gehalt": [45000, 52000, 60000, 48000, 55000],
    "Bonus_prozent": [0.5, 0.75, 1.0, 0.0, 0.8],
}

df = pd.DataFrame(daten)

df["Gesamtgehalt"] = df["Gehalt"] * (1 + df["Bonus_prozent"])

gut_bezahlt = df[df["Gehalt"] > 54000]

abteilung_schnitt = df.groupby("Abteilung")["Gehalt"].mean().round(2)

print("--- Komplette Tabelle ---")
print(df)
print("\n--- Gefiltert (> 54000 € Grundgehalt) ---")
print(gut_bezahlt[["Name", "Abteilung", "Gesamtgehalt"]])
print("\n--- Durchschnittsgehalt nach Abteilung ---")
print(abteilung_schnitt)

st.scatter_chart(
    df,
    x="Name",
    y="Gesamtgehalt",
    color="Abteilung",
    size="Gesamtgehalt",
)

with st.expander("Rohdaten anzeigen"):
    st.dataframe(df)
