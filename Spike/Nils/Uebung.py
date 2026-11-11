
import pandas as pd 
import plotly.express as px 
import streamlit as st 


st.title("Gehaltsvergleich im Koordinatensytem")


trainings = [
    {"Nummer1": "Lauf1", "distanz_km": 5.2, "dauer_min": 26},
    {"Nummer2": "Lauf2", "distanz_km": 10.0, "dauer_min": 55},
    {"Nummer3": "Lauf3", "distanz_km": 15.0, "dauer_min": 80},
    {"Nummer4": "Rad1", "distanz_km": 50.0, "dauer_min": 120},
    {"Nummer5": "Rad2", "distanz_km": 200.0, "dauer_min": 400},
]

gesamt_distanz = 0
for train in trainings:
    gesamt_distanz += train["distanz_km"]

print("Gesamtdistanz:",round( gesamt_distanz, 1), "km")

Zeit = 0

for train in trainings:

    Zeit += train["dauer_min"]

    print("Gesamtdauer:", round(Zeit,1), "min")
    

Durchschnittszeit = 0 
Durchlaufanzahl_Zeit = 0
for train in trainings:
    Durchlaufanzahl_Zeit += 1
    Durchschnittszeit += train["dauer_min"]
    Durchschnittszeit = (Durchschnittszeit / Durchlaufanzahl_Zeit)

print("Durchschnittszeit:", round(Durchschnittszeit, 1), "min")


Druchschnittsdistanz = 0
Durchlaufanzahl_Distanz = 0

for train in trainings: 
    
    Durchlaufanzahl_Distanz += 1
    Druschnittsdistanz += train["distanz_km"]
    Durchschnittsdistanz = Druchschnittsdistanz / Durchlaufanzahl_Distanz


print("Durchschnittsdistanz:", round(Durchschnittsdistanz, 1), "km")


Druchsnittsgeschwindigkeit = Durchschnittsdistanz / (Durchschnittszeit / 60)
print("Durchschnittsgeschwindigkeit:", round(Druchsnittsgeschwindigkeit, 1), "km/h")



daten = {
    "Name": ["Anna", "Ben", "Clara", "David", "Elena"],
    "Abteilung": ["Vertrieb", "Marketing", "IT", "Finanzen", "HR"],
    "Gehalt": [45000, 52000, 60000, 48000, 55000],
    "Bonus_prozent": [0.5, 0.75, 1.0, 0.0, 0.8]
}

df = pd.DataFrame(daten)

df["Gesamtgehalt"] = df["Gehalt"] * (1 + df["Bonus_prozent"])

gut_bezahlt = df[df["Gehalt"] > 54000]

abteilung_schnitt = (df.groupby("Abteilung")["Gehalt"].mean().round(2))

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
    