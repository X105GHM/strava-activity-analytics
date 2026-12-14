# strava-activity-analytics
Self-hosted training analytics platform for Strava activity data, sensor streams and long-term performance analysis.

**Unofficial project. Not affiliated with or endorsed by Strava.**

## Projektinfo
Die App liest Aktivitätsdaten über eine API aus der Strava-App ein, sie wertet diese im Backend mit einem objektorientierten Datenmodell aus und stellt sie der Benutzer-Oberfläche (Streamlit) zur Verfügung.
- **Version, Team, Maintainer, Tags:** siehe [`src/application.py`](src/application.py)
- **Anzeige in der App:** dieselben Informatione werden als Fußnote in der Streamlit-Oberfläche geploted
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
```text
strava-activity-analytics/
├── data/
│   ├── activities/
│   │   ├── 1_Testdatei_20661842262.csv
│   │   ├── 20606834563.csv
│   │   ├── 20611704874.csv
│   │   ├── 20619925942.csv
│   │   ├── 20638925023.csv
│   │   ├── 20677939962.csv
│   │   ├── 20689996001.csv
│   │   ├── 20700367668.csv
│   │   ├── 20703475774.csv
│   │   ├── 20711562377.csv
│   │   ├── 20726601737.csv
│   │   ├── 20730048981.csv
│   │   ├── 20751468784.csv
│   │   ├── 20768462966.csv
│   │   ├── 20782001010.csv
│   │   ├── 20792576421.csv
│   │   ├── 20806095295.csv
│   │   ├── 20820766529.csv
│   │   ├── 20844370240.csv
│   │   └── 20859020029.csv
│   ├── measurement_points/
│   │   ├── 1_Testdatei_20661842262.csv
│   │   ├── 20606834563.csv
│   │   ├── 20611704874.csv
│   │   ├── 20619925942.csv
│   │   ├── 20638925023.csv
│   │   ├── 20677939962.csv
│   │   ├── 20689996001.csv
│   │   ├── 20700367668.csv
│   │   ├── 20703475774.csv
│   │   ├── 20711562377.csv
│   │   ├── 20726601737.csv
│   │   ├── 20730048981.csv
│   │   ├── 20751468784.csv
│   │   ├── 20768462966.csv
│   │   ├── 20782001010.csv
│   │   ├── 20792576421.csv
│   │   ├── 20806095295.csv
│   │   ├── 20820766529.csv
│   │   ├── 20844370240.csv
│   │   └── 20859020029.csv
│   └── README.md
├── Docs/
│   └── Sprints/
│       ├── Sprint01/
│       │   ├── meetup15_10_26.md
│       │   ├── Protokoll Projektbesprechung 1.pdf
│       │   └── sprint-1.md
│       ├── Sprint02/
│       │   ├── sprint-2.md
│       │   └── Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 2.pdf
│       ├── Sprint03/
│       │   ├── sprint-3.md
│       │   └── Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 3.5.pdf
│       └── Sprint04/
│           └── sprint-4.md
├── Secrets/
│   └── secrets.py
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
│   │   ├── app.py
│   │   ├── test.txt
│   │   └── Uebung.py
│   └── Phil/
│       ├── app.py
│       └── Test.py
├── src/
│   ├── Backend/
│   │   ├── __init__.py
│   │   ├── aktivitaeten_service.py
│   │   ├── Anzeigehelper.md
│   │   ├── API-Anbingung.md
│   │   ├── datenmodell.py
│   │   ├── einheiten.py
│   │   ├── Interface.md
│   │   ├── interface.py
│   │   └── server_client.py
│   ├── frontend/
│   │   ├── components/
│   │   │   ├── __init__.py
│   │   │   ├── chart.py
│   │   │   ├── felddefinitionen.py
│   │   │   └── overview.py
│   │   ├── __init__.py
│   │   ├── app.py
│   │   └── README.md
│   ├── __init__.py
│   └── application.py
├── .gitignore
├── app.py
├── git switch Overview
├── LICENSE
├── README.md
├── requirements.txt
└── REST_API.md
```

## Python-Code prüfen

Im Projektverzeichnis mit aktivierter Python-3.12-Umgebung ausführen:

```sh
python -m pip install -r requirements.txt -r requirements-lint.txt
make check
```

`make format` sortiert die Imports mit isort und formatiert den Code mit Black. `make check` prüft die Imports, die Formatierung und den Code mit Pylint. `make lint` führt Pylint einzeln aus. Unter Windows gibt es dieselben Ziele über `.\make.bat`, zum Beispiel `.\make.bat check`.

Die Regeln stehen in `pyproject.toml`. Für Python gelten vier Leerzeichen und maximal 120 Zeichen pro Zeile. GitHub Actions führt bei Pushes und Pull Requests den PEP-8-Check auf Ubuntu aus.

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

