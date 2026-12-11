## Datenschnittstelle – `interface.py`

Die `interface.py` stellt eine gemeinsame Schnittstelle für das Frontend und die Analyse bereit. Sie verwaltet bereits geladene Aktivitäten, Detaildaten und Messpunkte zentral im Arbeitsspeicher.

### Aufbau

Die Datenbeschaffung ist in vier Module unterteilt:

| Datei | Beschreibung |
|---|---|
| `datenmodell.py` | Definition der Aktivitäten, Messpunkte und zugehörigen Eigenschaften |
| `server_client.py` | Kommunikation mit dem API-Server |
| `aktivitaeten_service.py` | Umwandlung der API-Antworten in Datenmodellobjekte |
| `interface.py` | Zentrale Verwaltung und Bereitstellung der geladenen Daten |

Das Frontend und die Analyse sollen für die Datenbeschaffung ausschließlich auf die gemeinsame Instanz `daten` zugreifen.

### Funktionsweise

- Aktivitäten werden standardmäßig in Blöcken von 25 Aktivitäten geladen.
- Detaildaten und Messpunkte werden erst bei Bedarf nachgeladen (Lazy Loading).
- Bereits geladene Daten werden im Arbeitsspeicher zwischengespeichert.
- Pro Aktivitäts-ID wird ein gemeinsames Aktivitätsobjekt verwaltet.
- Beim Nachladen von Details bleibt das ursprüngliche Aktivitätsobjekt erhalten.
- Gleichzeitige Ladezugriffe aus mehreren Threads werden durch einen `RLock` synchronisiert.

### Import der Schnittstelle

```python
from src.Backend.schnittstelle.interface import daten
```

Der Importpfad muss gegebenenfalls an die Position der aufrufenden Datei innerhalb der Projektstruktur angepasst werden.

### Beispiel: Verwendung im Frontend

#### Aktivitätenübersicht laden

```python
aktivitaeten, next_offset, has_more = daten.aktivitaeten()
```

Standardmäßig werden die ersten 25 Aktivitäten geladen.

```python
for aktivitaet in aktivitaeten:
    print(aktivitaet.name)
    print(aktivitaet.distance_m)
    print(aktivitaet.start_date)
```

#### Weitere Aktivitäten laden

```python
if has_more:
    weitere, next_offset, has_more = daten.aktivitaeten(
        offset=next_offset
    )

    aktivitaeten.extend(weitere)
```

#### Einzelne Aktivität öffnen

Wählt der Benutzer beispielsweise eine Aktivität aus der Übersicht aus, können die zugehörigen Detaildaten nachgeladen werden.

```python
activity_id = aktivitaeten[0].activity_id

aktivitaet = daten.aktivitaet(
    activity_id,
    mit_details=True
)
```

#### Messpunkte für Diagramme laden

```python
messpunkte = daten.messpunkte(activity_id)

for punkt in messpunkte:
    print(punkt.elapsed_seconds)
    print(punkt.heartrate_bpm)
    print(punkt.speed_m_s)
```

Die Messpunkte stehen anschließend ebenfalls direkt im Aktivitätsobjekt zur Verfügung.

```python
aktivitaet.messpunkte
```

### Beispiel: Verwendung in der Analyse

Die Analyse kann unabhängig vom Frontend auf dieselbe Schnittstelle zugreifen.

```python
from src.Backend.schnittstelle.interface import daten

aktivitaet = daten.aktivitaet(
    activity_id,
    mit_details=True
)

messpunkte = daten.messpunkte(activity_id)

print(aktivitaet.pause_time_s)
print(aktivitaet.pause_percent)
```

Dabei muss `activity_id` die ID der zu analysierenden Aktivität enthalten.

Falls das Frontend diese Daten innerhalb desselben Python-Prozesses bereits geladen hat, erfolgt keine erneute Anfrage an den Server.

### Sportartspezifische Eigenschaften

Die im Datenmodell definierten Properties können weiterhin direkt verwendet werden.

```python
from src.Backend.modelle.datenmodell import (
    RadAktivitaet,
    LaufAktivitaet,
    SchwimmAktivitaet
)

if isinstance(aktivitaet, RadAktivitaet):
    print(aktivitaet.average_speed_km_h)

elif isinstance(aktivitaet, LaufAktivitaet):
    print(aktivitaet.average_pace_min_km)
    print(aktivitaet.kilometer_zwischenzeiten)

elif isinstance(aktivitaet, SchwimmAktivitaet):
    print(aktivitaet.average_pace_min_100m)
    print(aktivitaet.zwischenzeiten_100m)
```

Für die Berechnung der Zwischenzeiten müssen zuvor die Messpunkte geladen worden sein.

### Übersicht der Schnittstellenmethoden

| Methode | Rückgabewert |
|---|---|
| `daten.aktivitaeten()` | Aktivitätenliste, nächster Offset und Fortsetzungsflag |
| `daten.aktivitaet(activity_id)` | Einzelnes Aktivitätsobjekt |
| `daten.aktivitaet(activity_id, mit_details=True)` | Aktivitätsobjekt mit Detaildaten |
| `daten.messpunkte(activity_id)` | Liste der Messpunkte |

### Hinweise

- Die Daten bleiben für die Dauer der Programmlaufzeit im Arbeitsspeicher.
- Es findet aktuell keine automatische Aktualisierung oder Bereinigung des Speichers statt.
- Frontend und Analyse müssen innerhalb desselben Python-Prozesses ausgeführt werden, um den gemeinsamen Speicher zu nutzen.
- Die zurückgegebenen Objekte sind gemeinsam verwendete Referenzen und keine Kopien.
- Der `RLock` schützt die internen Ladeoperationen, nicht die nachträgliche Bearbeitung der zurückgegebenen Objekte.
- Fehler bei der Datenbeschaffung werden an die aufrufende Komponente weitergegeben.

### KI-Hinweis

Die grundlegende Architektur und das Konzept der Schnittstelle wurden selbst entwickelt. Die konkrete Implementierung wurde nach ersten eigenen Implementierungsversuchen und simulierten Anwendungsfällen mit Unterstützung von ChatGPT überarbeitet und getestet. Insbesondere die Objektverwaltung, die Zwischenspeicherung und die Synchronisation der Ladezugriffe wurden dabei verbessert.

Bei Fragen zur Schnittstelle oder deren Verwendung gerne an Danilo wenden.

## Datenschnittstelle – `interface.py`

Die `interface.py` stellt eine gemeinsame Schnittstelle für das Frontend und die Analyse bereit. Sie verwaltet bereits geladene Aktivitäten, Detaildaten und Messpunkte zentral im Arbeitsspeicher.

### Aufbau

Die Datenbeschaffung ist in vier Module unterteilt:

| Datei | Beschreibung |
|---|---|
| `datenmodell.py` | Definition der Aktivitäten, Messpunkte und zugehörigen Eigenschaften |
| `server_client.py` | Kommunikation mit dem API-Server |
| `aktivitaeten_service.py` | Umwandlung der API-Antworten in Datenmodellobjekte |
| `interface.py` | Zentrale Verwaltung und Bereitstellung der geladenen Daten |

Das Frontend und die Analyse sollen für die Datenbeschaffung ausschließlich auf die gemeinsame Instanz `daten` zugreifen.

### Funktionsweise

- Aktivitäten werden standardmäßig in Blöcken von 25 Aktivitäten geladen.
- Detaildaten und Messpunkte werden erst bei Bedarf nachgeladen (Lazy Loading).
- Bereits geladene Daten werden im Arbeitsspeicher zwischengespeichert.
- Pro Aktivitäts-ID wird ein gemeinsames Aktivitätsobjekt verwaltet.
- Beim Nachladen von Details bleibt das ursprüngliche Aktivitätsobjekt erhalten.
- Gleichzeitige Ladezugriffe aus mehreren Threads werden durch einen `RLock` synchronisiert.

### Import der Schnittstelle

```python
from src.Backend.schnittstelle.interface import daten
```

Der Importpfad muss gegebenenfalls an die Position der aufrufenden Datei innerhalb der Projektstruktur angepasst werden.

### Beispiel: Verwendung im Frontend

#### Aktivitätenübersicht laden

```python
aktivitaeten, next_offset, has_more = daten.aktivitaeten()
```

Standardmäßig werden die ersten 25 Aktivitäten geladen.

```python
for aktivitaet in aktivitaeten:
    print(aktivitaet.name)
    print(aktivitaet.distance_m)
    print(aktivitaet.start_date)
```

#### Weitere Aktivitäten laden

```python
if has_more:
    weitere, next_offset, has_more = daten.aktivitaeten(
        offset=next_offset
    )

    aktivitaeten.extend(weitere)
```

#### Einzelne Aktivität öffnen

Wählt der Benutzer beispielsweise eine Aktivität aus der Übersicht aus, können die zugehörigen Detaildaten nachgeladen werden.

```python
activity_id = aktivitaeten[0].activity_id

aktivitaet = daten.aktivitaet(
    activity_id,
    mit_details=True
)
```

#### Messpunkte für Diagramme laden

```python
messpunkte = daten.messpunkte(activity_id)

for punkt in messpunkte:
    print(punkt.elapsed_seconds)
    print(punkt.heartrate_bpm)
    print(punkt.speed_m_s)
```

Die Messpunkte stehen anschließend ebenfalls direkt im Aktivitätsobjekt zur Verfügung.

```python
aktivitaet.messpunkte
```

### Beispiel: Verwendung in der Analyse

Die Analyse kann unabhängig vom Frontend auf dieselbe Schnittstelle zugreifen.

```python
from src.Backend.schnittstelle.interface import daten

aktivitaet = daten.aktivitaet(
    activity_id,
    mit_details=True
)

messpunkte = daten.messpunkte(activity_id)

print(aktivitaet.pause_time_s)
print(aktivitaet.pause_percent)
```

Dabei muss `activity_id` die ID der zu analysierenden Aktivität enthalten.

Falls das Frontend diese Daten innerhalb desselben Python-Prozesses bereits geladen hat, erfolgt keine erneute Anfrage an den Server.

### Sportartspezifische Eigenschaften

Die im Datenmodell definierten Properties können weiterhin direkt verwendet werden.

```python
from src.Backend.modelle.datenmodell import (
    RadAktivitaet,
    LaufAktivitaet,
    SchwimmAktivitaet
)

if isinstance(aktivitaet, RadAktivitaet):
    print(aktivitaet.average_speed_km_h)

elif isinstance(aktivitaet, LaufAktivitaet):
    print(aktivitaet.average_pace_min_km)
    print(aktivitaet.kilometer_zwischenzeiten)

elif isinstance(aktivitaet, SchwimmAktivitaet):
    print(aktivitaet.average_pace_min_100m)
    print(aktivitaet.zwischenzeiten_100m)
```

Für die Berechnung der Zwischenzeiten müssen zuvor die Messpunkte geladen worden sein.

### Übersicht der Schnittstellenmethoden

| Methode | Rückgabewert |
|---|---|
| `daten.aktivitaeten()` | Aktivitätenliste, nächster Offset und Fortsetzungsflag |
| `daten.aktivitaet(activity_id)` | Einzelnes Aktivitätsobjekt |
| `daten.aktivitaet(activity_id, mit_details=True)` | Aktivitätsobjekt mit Detaildaten |
| `daten.messpunkte(activity_id)` | Liste der Messpunkte |

### Hinweise

- Die Daten bleiben für die Dauer der Programmlaufzeit im Arbeitsspeicher.
- Es findet aktuell keine automatische Aktualisierung oder Bereinigung des Speichers statt.
- Frontend und Analyse müssen innerhalb desselben Python-Prozesses ausgeführt werden, um den gemeinsamen Speicher zu nutzen.
- Die zurückgegebenen Objekte sind gemeinsam verwendete Referenzen und keine Kopien.
- Der `RLock` schützt die internen Ladeoperationen, nicht die nachträgliche Bearbeitung der zurückgegebenen Objekte.
- Fehler bei der Datenbeschaffung werden an die aufrufende Komponente weitergegeben

### KI-Hinweis

Die grundlegende Architektur und das Konzept der Schnittstelle wurden selbst entwickelt. Die konkrete Implementierung wurde nach ersten eigenen Implementierungsversuchen und simulierten Anwendungsfällen mit Unterstützung von ChatGPT überarbeitet und getestet. Insbesondere die Objektverwaltung, die Zwischenspeicherung und die Synchronisation der Ladezugriffe wurden dabei verbessert.

Bei Fragen zur Schnittstelle oder deren Verwendung gerne an Danilo wenden.
