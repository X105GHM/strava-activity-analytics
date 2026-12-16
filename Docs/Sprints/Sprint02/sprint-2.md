# Sprint 2 (29.10. - 12.11.)
PO: Phil Bitter
Scrum Master: Daniel Wild und Phil Bitter
## Planning
### Sprintziel: 
Aktivitätsdaten aus Strava können eingelesen und in einem ersten Diagramm angezeigt werden
### Stories: 
- #56 /#57 Ordnerstruktur src/ anlegen
    - #60 Eigene Ordnerstruktur für Datenformat der Schnittstelle Backend und Frontend
    - #61 Eigene Ordnerstruktur für das Streamlit-Gerüst
- #2 Beispiel-Datensatz im Repository zur Verfügung stellen
    - #2.1 Anpassung der Test-Datensturktur
- #47 Datenformat der Schnittstelle Backend → Frontend festlegen
    - #48 Datenumfang festlegen
    - #49 Beispiel-Datensatz im Repository zur Verfügung stellen
- #4 Ergebnisse im Repository festhalten
- #50 Streamlit Grundgerüst
    - #51 Aktivitäts-Übersicht einbauen
    - #52 Interaktives Diagramm einbauen
- #58 Python-Grundlagen üben #73,#72
- #53 Diagramm um Achsen-Umschaltung und Zoom erweitern
    - #54 X-Achse umschaltbar machen
    - #55 Bereichs-Slider für Ausschnitt einbauen

## Review

**Ziel erreicht?** Größtenteils

- **Fertig:** #47, #48, #49, #51, #56, #57, #58, #60, #61, #70
- **Zurück ins Backlog:** #50, #52, #53, #54, #55

### Feedback

#### Ergebnis

- Datenformat der Schnittstelle Backend → Frontend, Datenumfang und Ordnerstruktur stehen.
- Testdaten: 20 Trainings, je Training eine CSV-Datei.
- Frontend: Aktivitäts-Übersicht (Phil) und interaktives Diagramm mit Bereichs-Slider (Matthias) sind vorhanden.
=> Nun müssen beide dieser Frontend Komponenten Verknüpft werden, weshalb dies gesammelt nochmals in die nächst Iteration übergeht #51 -#55


#### Offen

- Übersicht und Diagramm sind noch nicht in einer gemeinsamen App zusammengeführt.
- X-Achse umschaltbar und Zoom sind in Bearbeitung, es gibt noch kein vorzeigbares Ergebnis. Die zugehörigen Tasks gehen deshalb zurück ins Backlog.

## Retro

### Was lief gut
- Starke Gruppendynamik, viele motivierte Teammitglieder.
- Der Fortschritt war insgesamt höher als erwartet.
- Die Backlog-Einträge hatten eine nachvollziehbare Begründung und konkrete Akzeptanzkriterien.

### Was haben wir gelernt
- Backlog-Einträge sollen direkt einer Person zugeordnet werden statt abschnittsweise. So entfallen unnötige Absprachen.
- Einträge brauchen zusätzlich eine Priorität, damit der Umfang pro Sprint realistisch bleibt.
- Strukturierung und Aufbau von Backlogs mit Anforderungskriterien (Phil).
- Python-Klassen und der Umgang mit Streamlit (alle).
- Eine Gruppe mit sechs Personen zu organisieren, ist aufwendiger als gedacht.
- Die Sprint Review ist der wichtigste Termin im Projekt.

### Was hat gefehlt
- Direkte Zuordnung, Priorisierung .
- Mehr Absprache im Team um eine bessere Übersicht über den Gesamtstand zuerhalten (Daily für jeden).
- Mehr Einarbeitung in die Themen (z. B. Streamlit, Datenmodell), damit alle bei der Umsetzung sicher starten können.
### Maßnahme
- **Was:** Jedes Backlog-Item bekommt eine verantwortliche Person, eine Priorität und eine Aufwandsschätzung. Bei Unklarheiten klären wir kurz vor Sprintstart, wer Unterstützung braucht.
- **Wer:** Phil
- **Bis wann:** Sprint-Planung Sprint 3