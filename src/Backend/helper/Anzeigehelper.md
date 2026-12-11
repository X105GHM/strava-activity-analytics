# Einheiten und Feldtitel im Frontend

Die Beispiele verwenden Aktivitäten und Messpunkte aus dem [Datenmodell](../modelle/datenmodell.py). Für Umrechnungen und Formatierungen importiert das Frontend die Funktionen aus [einheiten.py](einheiten.py). Deutsche Feldnamen und Einheiten stehen in der [Frontend-Konfiguration](../../frontend/config/felddefinitionen.py).

## Auswahlfelder und Diagrammachsen

`FELDER` ordnet jedem Attribut und jeder öffentlichen Property ein Paar aus deutscher Bezeichnung und Einheit zu. Für Felder wie `name` oder `moving` ist die Einheit `None`. Die Schlüssel bleiben beim Datenzugriff erhalten.

```python
from src.frontend.config.felddefinitionen import FELDER, feldtitel

# Beispiel mit einem Messpunkt aus aktivitaet.messpunkte
kanaele = [key for key in ("distance_m", "watts", "cadence") if hasattr(punkt, key)]
auswahl = {key: FELDER[key][0] for key in kanaele}
key = "distance_m"
achsenname = feldtitel(key, punkt)  # Distanz [m]
wert = getattr(punkt, key)          # numerischer Wert in Metern
```

`feldtitel("cadence", punkt)` ergibt beim Radfahren „Trittfrequenz [U/min]“, beim Laufen „Laufkadenz [1/min]“. Dasselbe gilt für `average_cadence` mit einem Aktivitätsobjekt. Die Laufkadenz behält die Zählweise der Quelle. Schwimmmesspunkte besitzen kein Kadenzfeld. Für CSV-Daten mit abweichenden Spaltennamen muss das Frontend den Modellnamen zuordnen, etwa `average_heartrate` zu `average_heartrate_bpm`.

## Zahlen umrechnen

| Funktion in `src.Backend.helper.einheiten` | Beispiel |
|---|---|
| `zeit_umrechnen(wert, von, nach)` | `zeit_umrechnen(90_000, "ms", "min")` → 1,5. Einheiten sind `ms`, `s`, `min`, `h`. |
| `m_s_in_km_h`, `km_h_in_m_s` | 5 m/s ↔ 18 km/h |
| `meter_in_kilometer`, `kilometer_in_meter` | 1500 m ↔ 1,5 km |
| `watt_in_kilowatt`, `kilowatt_in_watt` | 250 W ↔ 0,25 kW |
| `kilojoule_in_wh`, `wh_in_kilojoule` | 360 kJ ↔ 100 Wh |

Die Funktionen liefern Zahlen für Diagramme und Berechnungen. Ein fehlender Wert bleibt `None`. Bei einer Umrechnung auch die angezeigte Einheit anpassen, etwa von „Distanz [m]“ auf „Distanz [km]“. Beim Radfahren liefert die vorhandene Property `average_speed_km_h` bereits den passenden Zahlenwert für `feldtitel("average_speed_km_h")`.

## Dauer und Pace anzeigen

```python
from src.Backend.helper.einheiten import formatiere_dauer, formatiere_pace
from src.frontend.config.felddefinitionen import FELDER

dauer = formatiere_dauer(aktivitaet.moving_time_s)  # 3661 s → "01:01:01"

# LaufAktivitaet; beim Schwimmen entsprechend "average_pace_min_100m" verwenden.
key = "average_pace_min_km"
pace = formatiere_pace(getattr(aktivitaet, key))
anzeige = f"{pace} {FELDER[key][1]}" if pace is not None else "–"
# 5,5 Dezimalminuten pro Kilometer → "5:30 min/km"
```

Die Formatter runden auf ganze Sekunden, ab einer halben Sekunde aufwärts. Stunden laufen über 24 hinaus. Für fehlende, negative oder nicht endliche Werte liefern sie `None`. Eine Dauer von null ergibt `00:00:00`, eine Pace von null ist undefiniert. Die Properties des Modells bestimmen die Bezugsstrecke und berücksichtigen bei Messpunkten das Bewegungsflag.

KI-Hinweis: Diese Anleitung wurde mit Unterstützung von ChatGPT erstellt.
