# Strava-Backend – Schnittstelle für das Frontend

## Grundidee

Die Aktivitäten werden schrittweise geladen, damit nicht unnötig viele Daten auf einmal abgerufen werden:

1. Beim Öffnen werden zunächst die Grunddaten der ersten 25 Aktivitäten geladen.
2. Beim weiteren Scrollen werden die nächsten 25 Aktivitäten nachgeladen.
3. Erst wenn eine Aktivität ausgewählt wird, werden ihre vollständigen Details und Messdaten (Streams) geladen.

## 1. API-Zugangsdaten überprüfen

Die Datei `Secrets/secrets.py` sollte bereits im Projekt vorhanden sein. Sie muss nicht neu erstellt werden.

Bitte überprüft darin folgende zwei Angaben:

- **API-URL:** Die bisherige URL muss durch die neue URL ersetzt werden: `https://strava-api.x105ghm.com`
- **API-Token:** Prüft, ob euer persönlicher API-Token in der Datei eingetragen ist. Falls nicht, tragt euren eigenen Token ein.

Die Angaben sehen grundsätzlich so aus:

```python
API_BASE_URL = "https://strava-api.x105ghm.com"
API_TOKEN = "Hier den eigenen API-Token eintragen"
```

Die URL ist für alle gleich. Jeder verwendet aber seinen eigenen persönlichen API-Token. Der Token muss innerhalb der Anführungszeichen stehen.

## 2. Funktionen importieren

```python
from src.Backend.datenzugriff.aktivitaeten_service import (
    lade_aktivitaeten,
    lade_aktivitaetsdetails,
    lade_messpunkte,
    lade_aktivitaet_mit_messpunkten
)
```

## 3. Aktivitäten laden

```python
aktivitaeten, next_offset, has_more = lade_aktivitaeten()
```

**Parameter:**

| Parameter     | Bedeutung                             | Standardwert |
| ------------- | ------------------------------------- | ------------ |
| `offset`      | Startposition für den Abruf           | `0`          |
| `limit`       | Anzahl der Aktivitäten pro Abruf      | `25`         |
| `athlete_id`  | Strava-Athleten-ID                    | `123819809`  |
| `config_path` | Optionaler Pfad zur API-Konfiguration | `None`       |
| `timeout`     | Maximale Wartezeit in Sekunden        | `120.0`      |

**Rückgabewerte:**

- `aktivitaeten`: Liste von Aktivitätsobjekten aus `datenmodell.py`.
- `next_offset`: Startposition für den nächsten Abruf.
- `has_more`: `True`, wenn die geladene Seite vollständig war und eine weitere Seite möglich ist.

**Weitere Aktivitäten nachladen:**

```python
weitere, next_offset, has_more = lade_aktivitaeten(
    offset=next_offset
)
aktivitaeten.extend(weitere)
```

Der neue `next_offset` wird beim nächsten Aufruf übergeben. Die zusätzlichen Aktivitäten werden an die vorhandene Liste angehängt.

Jedes Aktivitätsobjekt enthält unter anderem:

- `aktivitaet.activity_id`: eindeutige Aktivitäts-ID
- `aktivitaet.name`: Name der Aktivität
- `aktivitaet.sport_type`: Sportart
- `aktivitaet.distance_m`: Distanz in Metern

## 4. Details und Messpunkte laden

Für die ausgewählte Aktivität gibt es zwei Möglichkeiten:

**Einzelne Funktionen:**

```python
aktivitaet = lade_aktivitaetsdetails(aktivitaet)
messpunkte = lade_messpunkte(aktivitaet)
```

**Oder beides zusammen mit der Komfortfunktion:**

```python
aktivitaet = lade_aktivitaet_mit_messpunkten(aktivitaet)
```

Die Komfortfunktion lädt standardmäßig zuerst die vollständigen Details und anschließend die Messpunkte.

**Wichtig – welches Argument wird übergeben?**

Alle drei Funktionen erwarten ein bereits geladenes **Aktivitätsobjekt** vom Typ `Aktivitaet` oder einer passenden Unterklasse. Es wird also weder der Name noch eine einzelne ID übergeben.

Die ID befindet sich im Objekt unter `aktivitaet.activity_id`. Wird bei einer Auswahl zunächst nur die ID übermittelt, muss damit das passende Objekt aus der bereits geladenen Liste gesucht werden:

```python
ausgewaehlte_aktivitaet = next(
    (a for a in aktivitaeten if a.activity_id == ausgewaehlte_id),
    None
)

if ausgewaehlte_aktivitaet is not None:
    aktivitaet = lade_aktivitaet_mit_messpunkten(
        ausgewaehlte_aktivitaet
    )
```

Das Objekt wird ergänzt und wieder zurückgegeben. Die Messpunkte sind anschließend unter `aktivitaet.messpunkte` verfügbar.

**Zusätzliche Parameter:**

- `details_aktualisieren`: Nur bei der Komfortfunktion; standardmäßig `True`. Mit `False` werden die Detaildaten nicht erneut geladen.
- `config_path` und `timeout` können auch bei den Detail- und Messpunktfunktionen optional angegeben werden.

## Hinweise

- Alle Funktionen liefern Python-Objekte, keine rohen JSON-Daten.
- Fehlende optionale Messwerte können `None` sein.
- Sind keine Streams vorhanden, ist `aktivitaet.messpunkte` eine leere Liste.
