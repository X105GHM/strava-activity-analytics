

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

