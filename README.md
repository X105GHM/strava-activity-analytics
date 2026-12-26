# strava-activity-analytics
Self-hosted training analytics platform for Strava activity data, sensor streams and long-term performance analysis.

**Unofficial project. Not affiliated with or endorsed by Strava.**

## Projektinfo
Die App liest Aktivitätsdaten über eine API aus der Strava-App ein, sie wertet diese im Backend mit einem objektorientierten Datenmodell aus und stellt sie der Benutzer-Oberfläche (Streamlit) zur Verfügung.
- **Version, Team, Maintainer, Tags:** siehe [`src/application.py`](src/application.py)
- **Anzeige in der App:** dieselben Informatione werden als Fußnote in der Streamlit-Oberfläche geploted
- **Unit-Tests und CI:** [Testumfang, Coverage und GitHub Actions](tests/README.md)
- **API-Anbindung:** siehe [`REST_API.md`](REST_API.md)

## Installation
<!-- Dieser Abschnitt(Insatllation wurde mit KI erstellt) -->
Voraussetzung: Python 3.x (Version eintragen)

1. Repository klonen:

   ```bash
   git clone <repo-url>
   cd strava-activity-analytics
   ```

2. Virtuelle Umgebung anlegen und aktivieren:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # Linux/macOS
   ```

3. Abhängigkeiten installieren (siehe [`requirements.txt`](requirements.txt)):

   ```bash
   pip install -r requirements.txt
   ```

## Startvorgang
1. Erstellung einer Virtuellen Umgebung / prüfen ob diese aktiv ist
2. Wenn nicht bereits vorhanden mit ```git switch -c main ```  auf den Hauptzweig springen und mit  ```git pull ```  aktualisieren
3. Start der Benutzer-Oberfläche auf Streamlit 
```bash
streamlit run app.py
```
Die App öffnet sich im Browser (Standard: `http://localhost:8501`)

## Projektstruktur
<!-- STRUKTUR:START -->
```text
├── .github/
│   └── workflows/
│       └── einheiten-tests.yml
├── .vscode/
│   └── launch.json
├── Docs/
│   └── Sprints/
│       ├── Sprint01/
│       │   ├── Protokoll Projektbesprechung 1.pdf
│       │   ├── meetup15_10_26.md
│       │   └── sprint-1.md
│       ├── Sprint02/
│       │   ├── Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 2.pdf
│       │   └── sprint-2.md
│       ├── Sprint03/
│       │   ├── Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 3.5.pdf
│       │   └── sprint-3.md
│       └── Sprint04/
│           └── sprint-4.md
├── Readme_struktur/
│   ├── Readme.md
│   └── readme_struktur.py
├── Spike/
│   ├── Danilo/
│   │   ├── app.py
│   │   ├── datenmodell_entwurf.cpp
│   │   ├── einheiten.cpp
│   │   └── felddefinitionen.cpp
│   ├── Leo/
│   │   ├── Grundlagen/
│   │   │   ├── Basics.py
│   │   │   └── Streamlit_test
│   │   └── app.py
│   ├── Matt/
│   │   └── app.py
│   ├── Moritz/
│   │   ├── .gitignore
│   │   ├── Aktivitäten_analyse.py
│   │   ├── app.py
│   │   ├── daten.py
│   │   ├── funktionen.py
│   │   ├── server_client.py
│   │   ├── streamlit_app.py
│   │   ├── streamlit_test.py
│   │   ├── test_app.py
│   │   └── test_backend.py
│   ├── Nils/
│   │   ├── playground/
│   │   │   └── Übung_1.py
│   │   ├── Uebung.py
│   │   ├── app.py
│   │   └── test.txt
│   └── Phil/
│       ├── Test.py
│       └── app.py
├── data/
│   ├── activities/
│   │   └── … (20 Dateien)
│   ├── measurement_points/
│   │   └── … (20 Dateien)
│   └── README.md
├── src/
│   ├── Backend/
│   │   ├── analyse/
│   │   │   ├── distanzauswertung.py
│   │   │   ├── leistungszonen.py
│   │   │   ├── platzhalter.txt
│   │   │   ├── trainingsumfang_basis.py
│   │   │   └── trainingszeit.py
│   │   ├── api/
│   │   │   ├── API-Anbindung.md
│   │   │   ├── REST_API.md
│   │   │   ├── __init__.py
│   │   │   └── server_client.py
│   │   ├── datenzugriff/
│   │   │   ├── __init__.py
│   │   │   └── aktivitaeten_service.py
│   │   ├── helper/
│   │   │   ├── Anzeigehelper.md
│   │   │   ├── __init__.py
│   │   │   └── einheiten.py
│   │   ├── modelle/
│   │   │   ├── __init__.py
│   │   │   └── datenmodell.py
│   │   ├── schnittstelle/
│   │   │   ├── Interface.md
│   │   │   ├── __init__.py
│   │   │   └── interface.py
│   │   └── __init__.py
│   ├── frontend/
│   │   ├── components/
│   │   │   ├── charts/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base_chart.py
│   │   │   │   ├── heatmap_chart.py
│   │   │   │   └── metric_chart.py
│   │   │   ├── __init__.py
│   │   │   ├── activity_card.py
│   │   │   ├── activity_details.py
│   │   │   ├── footer.py
│   │   │   └── overview.py
│   │   ├── config/
│   │   │   ├── __init__.py
│   │   │   ├── display_config.py
│   │   │   └── felddefinitionen.py
│   │   ├── state/
│   │   │   ├── __init__.py
│   │   │   └── activity_feed.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── activities_view.py
│   │   │   └── second_view.py
│   │   ├── README.md
│   │   ├── __init__.py
│   │   └── app.py
│   ├── __init__.py
│   └── application.py
├── tests/
│   ├── README.md
│   └── test_einheiten.py
├── .gitignore
├── LICENSE
├── README.md
├── app.py
├── pytest.ini
├── requirements-dev.txt
└── requirements.txt
```
<!-- STRUKTUR:ENDE -->

## Erstes Meetup
- [Protokoll Projektbesprechung](<Docs/Sprints/Sprint01/Protokoll Projektbesprechung 1.pdf>)
## Sprintdokumentation:
- [Sprint 1](Docs/Sprints/Sprint01/sprint-1.md)
- [Sprint 2](Docs/Sprints/Sprint02/sprint-2.md) 
    - [Sprint 2 Präsentaiton](<Docs/Sprints/Sprint02/Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 2.pdf>)
- [Sprint 3](Docs/Sprints/Sprint03/sprint-3.md)
    - [Sprint 3 Präsentaiton](<Docs/Sprints/Sprint03/Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 3.5.pdf>)
- [Sprint 4](Docs/Sprints/Sprint04/sprint-4.md)

## Hinweis zur Benutzung der API
- [API Handbuch](REST_API.md)

