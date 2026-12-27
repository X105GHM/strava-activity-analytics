# strava-activity-analytics

Self-hosted training analytics platform for Strava activity data, sensor streams and long-term performance analysis.

**Unofficial project. Not affiliated with or endorsed by Strava.**

<!-- Die Überarbeitung dieser README-Datei wurde unter Verwendung von KI-Technologie von Claude durchgeführt und basiert auf dem vorherigen Stand. -->

## Inhalt
[Überblick](#überblick) · [Schnellstart](#schnellstart) · [Architektur](#architektur) · [Tests](#tests-und-codequalität) · [Projektstruktur](#projektstruktur) · [Handbuch](#handbuch)

**Aktuelles Sprintziel (Sprint 5):** Offene Aufgaben abschließen, Trainingsstatistiken ergänzen und die Codequalität verbessern.

## Überblick

Die App liest Strava-Aktivitäten über eine API ein, verarbeitet sie in einem objektorientierten Datenmodell und zeigt sie in einer Streamlit-Oberfläche an.

- Aktivitätenliste mit Detailansicht
- Interaktive Diagramme
- Berechnung von Leistungszonen und Trainingsumfang (derzeit nur im Backend)
- Version, Team und Maintainer: [`src/application.py`](src/application.py), in der App als Fußzeile sichtbar

## Schnellstart
Voraussetzungen: Git und Python 3.12 oder neuer.

```bash
git clone https://github.com/X105GHM/strava-activity-analytics.git
cd strava-activity-analytics
python -m venv .venv
```

**Zugangsdaten einrichten:** `Secrets/secrets.py` ist in der `.gitignore` und muss nach dem Klonen selbst angelegt werden. Siehe [API-Anbindung](src/Backend/api/API-Anbindung.md).

Virtuelle Umgebung aktivieren:

```bash
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux/macOS
```

Abhängigkeiten installieren und App starten:

```bash
pip install -r requirements.txt
python -m streamlit run src/frontend/app.py
```

Die App öffnet sich unter <http://localhost:8501>.

## Architektur

```mermaid
flowchart LR
    A[Strava API] --> B[REST-API-Server]
    B --> C[server_client.py]
    C --> D[Datenmodell]
    D --> E[interface.py]
    E --> F[Streamlit-Frontend]
```

| Schicht | Ordner | Aufgabe |
|---|---|---|
| Datenzugriff | `src/Backend/api`, `src/Backend/datenzugriff` | Daten laden |
| Modell und Analyse | `src/Backend/modelle`, `src/Backend/analyse` | Daten abbilden und auswerten |
| Schnittstelle | `src/Backend/schnittstelle` | Einzige Datenquelle der Oberfläche |
| Oberfläche | `src/frontend` | Darstellung und Benutzerinteraktion |

### Klassendiagramm

```mermaid
classDiagram
    direction TB

    Aktivitaet <|-- LandAktivitaet
    Aktivitaet <|-- SchwimmAktivitaet
    LandAktivitaet <|-- RadAktivitaet
    LandAktivitaet <|-- LaufAktivitaet

    Messpunkt <|-- LandMesspunkt
    Messpunkt <|-- SchwimmMesspunkt
    LandMesspunkt <|-- RadMesspunkt
    LandMesspunkt <|-- LaufMesspunkt

    Aktivitaet *-- "0..*" Messpunkt : messpunkte
    LaufAktivitaet ..> Zwischenzeit : berechnet
    SchwimmAktivitaet ..> Zwischenzeit : berechnet
```

- **Vererbung:** Aktivitäten und Messpunkte sind nach Sportart aufgebaut.
- **Komposition:** Eine Aktivität enthält ihre Messpunkte.
- **Properties:** Werte wie Pace oder Pausenanteil werden bei Bedarf berechnet statt gespeichert.

### Entwurfsentscheidungen

- **Streamlit:** Oberfläche und Diagramme entstehen überwiegend direkt in Python. Nur der Footer nutzt eigenes HTML und CSS.
- **Strava API statt GPX-Dateien:** Aktivitäten müssen nicht einzeln von Hand hochgeladen werden.
- **Vererbung:** Gemeinsame Werte liegen in der Basisklasse, sportartspezifische in den Unterklassen. Auch die Diagramme nutzen eine abstrakte Basisklasse.
- **SOLID und KISS:** Jede Schicht hat eine klare Aufgabe. Wo eine einfache Funktion reicht, braucht es keine Klasse.

## Tests und Codequalität

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Die Tests laufen zusätzlich über GitHub Actions. Der Code orientiert sich an PEP 8. Details: [Test-Dokumentation](tests/README.md).

## Projektstruktur

<details>
<summary>Projektbaum anzeigen</summary>

<!-- STRUKTUR:START -->
```text
├── .github/
│   └── workflows/
│       └── einheiten-tests.yml
├── .vscode/
│   └── launch.json
├── Docs/
│   └── Sprints/
│       ├── Pitch/
│       │   └── Abschlusspraesentation_V2.pdf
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
│       ├── Sprint04/
│       │   └── sprint-4.md
│       └── Sprint05/
│           └── sprint-5.md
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

</details>

## Handbuch

### Entwicklung
| Dokument | Inhalt |
|---|---|
| [Frontend](src/frontend/README.md) | Aufbau und Start der Oberfläche |
| [API-Anbindung](src/Backend/api/API-Anbindung.md) | Verbindung zur Datenquelle |
| [REST-API](src/Backend/api/REST_API.md) | Server und Endpunkte |
| [Schnittstelle](src/Backend/schnittstelle/Interface.md) | Übergabe zwischen Backend und Frontend |
| [Anzeige-Helfer](src/Backend/helper/Anzeigehelper.md) | Hilfsfunktionen für die Darstellung |
| [Testdaten](data/README.md) | Frühere Beispieldaten (nicht mehr genutzt) |
| [Tests](tests/README.md) | Testumfang und CI |
| [README-Struktur](Readme_struktur/Readme.md) | Projektbaum automatisch aktualisieren |

### Projektverlauf
| Sprint | Dokumentation | Präsentation |
|---|---|---|
| Start | [Projektbesprechung](<Docs/Sprints/Sprint01/Protokoll Projektbesprechung 1.pdf>) | |
| 1 | [Sprint 1](Docs/Sprints/Sprint01/sprint-1.md) | |
| 2 | [Sprint 2](Docs/Sprints/Sprint02/sprint-2.md) | [Review](<Docs/Sprints/Sprint02/Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 2.pdf>) |
| 3 | [Sprint 3](Docs/Sprints/Sprint03/sprint-3.md) | [Review](<Docs/Sprints/Sprint03/Strava-Activity-Analytics-vom-Backlog-zum-nutzbaren-Prototyp Sprint Review 3.5.pdf>) |
| 4 | [Sprint 4](Docs/Sprints/Sprint04/sprint-4.md) | |
| 5 | [Sprint 5](Docs/Sprints/Sprint05/sprint-5.md) | |
| Abschluss | | [Abschlusspräsentation](Docs/Sprints/Pitch/Abschlusspraesentation_V2.pdf) |

## Lizenz
Siehe [LICENSE](LICENSE).