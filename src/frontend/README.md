# Frontend (Streamlit)

Oberfläche der Strava Activity Analytics. Zeigt die Aktivitäten als Karten in einer Liste und zu einer ausgewählten Aktivität die Details mit Diagrammen.

## Voraussetzungen

Pakete aus der `requirements.txt` (u. a. `streamlit`, `pandas`, `plotly`):

```bash
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## App starten

Im Hauptverzeichnis des Repositorys:

```bash
python -m streamlit run src/frontend/app.py
```

Danach öffnet sich die App unter `http://localhost:8501`.

> **Wichtig:** Immer mit `python -m streamlit` starten, nicht nur mit `streamlit run`.
> Nur so wird das Hauptverzeichnis in den Suchpfad aufgenommen und die Imports
> `from src. ...` funktionieren. Sonst erscheint `ModuleNotFoundError: No module named 'src'`.

## Struktur

```
src/frontend/
├── app.py                    Einstiegspunkt: Seiteneinstellungen, Navigation, Footer
├── views/                    eine Datei pro Seite
│   ├── activities_view.py    Seite "Aktivitäten": Liste links, Details rechts
│   └── second_view.py        Platzhalter für die zweite Seite
├── config/                   Darstellung und Beschriftung (kein Streamlit)
│   ├── display_config.py     Icons/Farben der Sportarten und Messwerte, Wochentage
│   └── felddefinitionen.py   Deutsche Namen und Einheiten der Datenfelder
├── state/                    Zustand über Neuausführungen hinweg
│   └── activity_feed.py      Geladene Aktivitäten, Ladefortschritt, Auswahl
└── components/               Bausteine, die etwas zeichnen
    ├── activity_card.py      Karte einer Aktivität in der Liste
    ├── activity_details.py   Detailansicht mit Diagrammen
    ├── overview.py           Kennzahlen-Übersicht (derzeit nicht eingebunden)
    ├── footer.py             Fußzeile mit App-Infos
    └── charts/
        ├── base_chart.py     Abstrakte Basisklasse für alle Diagramme
        ├── metric_chart.py   Liniendiagramm mit auswählbaren Messwerten
        └── heatmap_chart.py  Heatmap Leistung vs. Herzfrequenz
```

### Wer darf wen importieren?

```
app.py → views/ → state/, components/ → config/
```

Die Abhängigkeiten zeigen nur in diese Richtung. `config/` kennt keine Komponenten,
Komponenten kennen keine Views. So entstehen keine zirkulären Imports.

## Datenzugriff

Das Frontend greift ausschließlich über die gemeinsame Instanz `daten` aus
`src/Backend/schnittstelle/interface.py` auf das Backend zu:

| Aufruf | Wo | Zweck |
|---|---|---|
| `daten.aktivitaeten(offset, limit)` | `state/activity_feed.py` | Eine Seite Aktivitäten für die Liste laden |
| `daten.aktivitaet(id, mit_details=True)` | `views/activities_view.py` | Details beim Klick auf eine Karte nachladen |
| `daten.messpunkte(id)` | `views/activities_view.py` | Messpunkte für die Diagramme laden |

`daten` lädt Details und Messpunkte pro Aktivität nur einmal und schreibt sie direkt
in das vorhandene Aktivitätsobjekt. Erneutes Anklicken einer Aktivität löst daher
keine neue Serveranfrage aus. Mehr dazu in `src/Backend/schnittstelle/Interface.md`.

Für Umrechnungen und Formatierungen (Pace, Dauer, km/h, ...) werden die Funktionen
aus `src/Backend/helper/einheiten.py` verwendet.

## Erweitern

### Neue Seite hinzufügen

1. In `views/` eine Datei anlegen, z. B. `statistics_view.py`, mit einer Funktion
   `show_statistics_view() -> None`. Der Seiteninhalt muss **in der Funktion** stehen,
   nicht direkt in der Datei.
2. In `app.py` die Seite in `st.navigation` eintragen:

   ```python
   st.Page(show_statistics_view, title="Statistik", icon="📊"),
   ```

### Neues Diagramm hinzufügen

1. In `components/charts/` eine Klasse anlegen, die von `Chart` erbt.
2. Die Methode `render()` implementieren. Mit `self._hasValues("spalte")` lässt sich
   prüfen, ob eine Spalte Werte enthält.
3. Das Diagramm in `components/activity_details.py` (oder einer View) aufrufen.

## Hinweise

- **`st.set_page_config`** steht nur in `app.py`. Es gilt für alle Seiten und darf
  nicht in Views oder Komponenten aufgerufen werden.
- **`st.session_state`** gilt für alle Seiten. Der Feed (`st.session_state.feed`)
  bleibt beim Seitenwechsel erhalten.
- Streamlit führt das Skript bei **jeder** Interaktion komplett neu aus. Was sich
  etwas merken soll, gehört in `st.session_state` bzw. nach `state/`.
- Nach dem Verschieben oder Neuanlegen von Dateien Streamlit mit **Strg+C** beenden
  und neu starten. Das automatische Neuladen erkennt solche Änderungen nicht immer.

---

=> Mit Hilfe von KI den Inhalt der README.md erstellt und überarbeitet.
