# pylint: disable=non-ascii-file-name
# Der Dateiname bleibt für bestehende Aufrufe der Übung erhalten.
"""Beispielrechnungen mit Trainingsdistanzen und Zeiten."""


def zeige_trainingsauswertung():
    """Gibt die Beispielauswertung der Trainingseinheiten aus."""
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

    print("Gesamtdistanz:", round(gesamt_distanz, 1), "km")

    zeit = 0

    for train in trainings:

        zeit += train["dauer_min"]

        print("Gesamtdauer:", round(zeit, 1), "min")

    durchschnittszeit = 0
    durchlaufanzahl_zeit = 0
    for train in trainings:
        durchlaufanzahl_zeit += 1
        durchschnittszeit += train["dauer_min"]
        durchschnittszeit = durchschnittszeit / durchlaufanzahl_zeit

    print("Durchschnittszeit:", round(durchschnittszeit, 1), "min")

    distanz_summe = 0
    durchlaufanzahl_distanz = 0

    for train in trainings:

        durchlaufanzahl_distanz += 1
        distanz_summe += train["distanz_km"]
        durchschnittsdistanz = distanz_summe / durchlaufanzahl_distanz

    print("Durchschnittsdistanz:", round(durchschnittsdistanz, 1), "km")

    durchschnittsgeschwindigkeit = durchschnittsdistanz / (durchschnittszeit / 60)
    print("Durchschnittsgeschwindigkeit:", round(durchschnittsgeschwindigkeit, 1), "km/h")


if __name__ == "__main__":
    zeige_trainingsauswertung()
