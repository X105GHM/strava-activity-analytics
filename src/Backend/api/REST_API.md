> **KI-Hinweis:** Diese Dokumentation wurde mit Unterstützung künstlicher Intelligenz (KI) erstellt. Sie kann Fehler enthalten. Maßgeblich ist das Verhalten der tatsächlich installierten API.

# Strava-Cache REST-API

**Stand:** 14.11.2026

**API-Basis-URL:** `https://strava-api.x105ghm.com/api/v1`

**Server und Dashboard:** `https://strava-api.x105ghm.com`

Die neue API liefert gespeicherte Aktivitätsübersichten, vollständige Aktivitätsdetails und Streams aus dem Strava-Cache. Sie ruft die Daten über die offizielle Strava-API ab; Datenabruf und Token-Erneuerung erledigen zentrale Hintergrunddienste. Es gibt keinen Browser-Scraper und keine serverseitige Trainingsanalyse.

**Für synchronisierte Strava-Aktivitäten immer `source=strava` angeben.** Ohne diesen Parameter wird aus Kompatibilitätsgründen das separate Projektarchiv abgefragt. Ein leeres Projektarchiv bedeutet nicht, dass im Strava-Cache keine Aktivitäten vorhanden sind.

Alle IDs, Namen, Messwerte und Token-Platzhalter in den Beispielen sind fiktiv. Vorhandene persönliche Zugangsdaten gehören nicht in diese Datei.

## 1. Authentifizierung und Freigaben

Jeder Datenendpunkt benötigt einen eigenen API-Token im HTTP-Header:

```http
Authorization: Bearer <API_TOKEN>
```

Alternativ:

```http
X-API-Key: <API_TOKEN>
```

Das sind die Tokens für den eigenen Datenserver, keine Strava Access Tokens, Refresh Tokens oder Client Secrets. Tokens nicht als Queryparameter übergeben.

Die vorhandenen Team-Tokens werden am neuen Host weiterverwendet. In bestehenden Konfigurationen mit dem Feld `API_BASE_URL` muss die neue Adresse stehen:

```python
API_BASE_URL = "https://strava-api.x105ghm.com/api/v1"
```

### Teamzugänge

Ein Team-Token kann nur die Strava-Aktivitäten abrufen, die der Administrator für die Person oder das ganze Team freigegeben hat. Die Rechte gelten gleichermaßen für Listen, Details und Streams.

Freigaben werden im Dashboard unter **Freigaben** verwaltet:

1. Strava-Account auswählen.
2. Einzelne Person oder **Ganzes Team** auswählen.
3. Bestimmte Aktivitäten markieren oder **Alle Aktivitäten dieses Accounts** wählen.
4. Freigabe bestätigen.

Eine Freigabe für alle Aktivitäten umfasst auch künftig synchronisierte Aktivitäten dieses Accounts. Teamfreigaben gelten für alle aktuellen und künftigen Teamzugänge. Einzel- und Teamfreigaben ergänzen sich; die Rücknahme einer Einzelregel hebt eine andere passende Teamfreigabe nicht auf.

Freigaben erweitern den Zugriff, verändern aber keine gespeicherten Aktivitätswerte. Eine deaktivierte Person kann ihre Tokens nicht mehr verwenden. Eine ausdrücklich ausgeführte Token-Rotation macht auch die zusätzlich übernommenen alten Tokens dieser Person ungültig.

### Persönliche Athleten-Keys

Ein persönlicher Key mit Rolle `athlete` bleibt an genau den eigenen Strava-Athleten gebunden. Er kann keine anderen Athleten auswählen. Team-Keys mit Aktivitätsfreigaben sind davon unabhängig.

Team-API-Tokens gewähren keinen Zugang zur Adminoberfläche. Ein alter Admin-API-Key ersetzt ebenfalls keine Dashboard-Anmeldung.

## 2. Schnellstart mit Windows CMD

Die folgenden Befehle liefern direkt JSON-Rohdaten. Sie benötigen kein Python-Skript.

```cmd
set "BASE=https://strava-api.x105ghm.com"
set "API=%BASE%/api/v1"
set "TOKEN=DEIN_API_TOKEN"
set "ATHLETE_ID=12345"
set "ACTIVITY_ID=67890"
```

Healthcheck ohne Token:

```cmd
curl.exe -sS "%BASE%/health"
```

Bis zu fünf freigegebene Strava-Aktivitäten:

```cmd
curl.exe -sS -H "Authorization: Bearer %TOKEN%" "%API%/activities?source=strava&limit=5"
```

Bis zu fünf Aktivitäten eines bestimmten Sportlers:

```cmd
curl.exe -sS -H "Authorization: Bearer %TOKEN%" "%API%/activities?source=strava&athlete_id=%ATHLETE_ID%&limit=5"
```

Details einer Aktivität:

```cmd
curl.exe -sS -H "Authorization: Bearer %TOKEN%" "%API%/activities/%ACTIVITY_ID%?source=strava"
```

Streams derselben Aktivität:

```cmd
curl.exe -sS -H "Authorization: Bearer %TOKEN%" "%API%/activities/%ACTIVITY_ID%/streams?source=strava"
```

`ATHLETE_ID` ist die Strava-Athlete-ID, nicht die interne Accountnummer 1 oder 2. Sie steht im Dashboard unter **Strava Accounts** und normalerweise in `athlete.id` der Aktivitätsantwort. Die Activity-ID steht unter **Freigaben** oder im Feld `id`.

Für HTTP-Status und Antwortheader bei der Fehlersuche `-i` ergänzen. Ein HTTP-Fehler kann ebenfalls einen JSON-Body haben; eine Antwort allein bedeutet noch keinen erfolgreichen Abruf.

## 3. Datenendpunkte

Die Pfade sind hier vollständig angegeben.

| Methode | Pfad | Funktion |
| --- | --- | --- |
| GET | `/health` | Datenbank-Healthcheck ohne Authentifizierung |
| GET | `/api/v1/activities` | Aktivitätsliste aus der gewählten Quelle |
| GET | `/api/v1/activities/{activity_id}` | Einzelne Aktivität; bei `source=strava` vollständige gespeicherte Details |
| GET | `/api/v1/activities/{activity_id}/streams` | Gespeicherte Streamantwort |
| GET | `/api/v1/athletes` | Eigenes Athletenprofil; nur mit persönlichem Athleten-Key |
| GET | `/api/v1/sync/status` | Jobstatus; persönlicher Athleten-Key sieht eigene Jobs, Admin-API-Key alle |
| GET | `/api/v1/archive` | Übersicht freigegebener Projektdateien |
| GET | `/api/v1/archive/{id}` | Download einer Projekt-Originaldatei |

**Team-Tokens erhalten bei `/api/v1/athletes` und `/api/v1/sync/status` weiterhin HTTP 403.** Eine Aktivitätsfreigabe macht diese Verwaltungs- und Profilendpunkte nicht zugänglich. Für eine Teamabfrage nach Sportler die bekannte Athlete-ID mit `/activities?source=strava&athlete_id=...` verwenden.

Swagger, ReDoc und die öffentliche OpenAPI-Datei sind deaktiviert.

## 4. Aktivitätsliste

```http
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&offset=0
```

| Parameter | Format / Werte | Standard | Bedeutung |
| --- | --- | --- | --- |
| `source` | `strava` oder `project` | `project` | Strava-Cache oder unabhängiges Projektarchiv |
| `athlete_id` | Integer | kein Filter | Nur diesen Athleten berücksichtigen; Freigaben gelten weiterhin |
| `limit` | Integer, 1 bis 1000 | **100** | Maximale Anzahl pro Antwort |
| `offset` | Integer ab 0 | 0 | Anzahl zu überspringender passender Aktivitäten |
| `after` | Unix-Zeitstempel in Sekunden | kein Filter | Startzeit größer oder gleich dieser Grenze |
| `before` | Unix-Zeitstempel in Sekunden | kein Filter | Startzeit strikt kleiner als diese Grenze |
| `include` | `summaries`, `details` oder `streams` | `summaries` | Übersichten, vollständige Details oder Details mit Streams |

Der Serverstandard beträgt 100 Aktivitäten pro Antwort. Die Beispiele mit `limit=5` und der Standard des separaten Python-Testprogramms begrenzen den Abruf bewusst auf fünf. Eine Freigabe aller Aktivitäten lädt nicht automatisch den gesamten Bestand herunter.

Bei Strava-Daten wird zuerst nach Berechtigung, Athlet und Zeitraum gefiltert, danach paginiert. Die Sortierung erfolgt nach gespeicherter Startzeit absteigend. Eine Aktivität wird nicht mehrfach geliefert, nur weil sowohl eine Personen- als auch eine Teamfreigabe passt.

### Antwortformat

Die Antwort ist ein **JSON-Array ohne zusätzliche Hülle**:

```json
[
  {
    "id": 67890,
    "athlete": {
      "id": 12345,
      "resource_state": 1
    },
    "name": "Beispiellauf",
    "sport_type": "Run",
    "start_date": "2026-11-01T09:00:00Z",
    "distance": 5000.0,
    "moving_time": 1500,
    "elapsed_time": 1560,
    "total_elevation_gain": 30.0,
    "average_speed": 3.333,
    "average_heartrate": 145.0
  }
]
```

Dieses Beispiel ist gekürzt. Weitere Felder der originalen Strava-Antwort bleiben erhalten.

Es gibt keine äußeren Felder `activities`, `total`, `limit`, `offset` oder `history_complete`. Ein leeres Ergebnis lautet `[]`. Es beschreibt nur den aktuell gespeicherten und für den Token sichtbaren Bestand unter den verwendeten Filtern, nicht die Vollständigkeit der gesamten Strava-Historie.

### Weitere Seiten und alle Aktivitäten

Beispiel mit Seitengröße fünf:

```http
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&offset=0
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&offset=5
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&offset=10
```

Für einen vollständigen Export `offset` jeweils um die Seitengröße erhöhen. Wenn weniger Einträge als angefordert zurückkommen, ist das Ende des momentan sichtbaren Bestands erreicht. Bei genau passender Gesamtzahl ist eine zusätzliche leere Seite normal.

**1000 ist das Seitenmaximum, keine Gesamtgrenze des gespeicherten Bestands.** Während einer laufenden Synchronisierung können sich Offset-Seiten verschieben. Clients sollten Aktivitäts-IDs zur Wiedererkennung verwenden.

### Zeitraum

Beispiel: Aktivitäten mit Start im November 2026, Grenzen in UTC:

```http
GET /api/v1/activities?source=strava&athlete_id=12345&after=1793491200&before=1796083200&limit=5
```

Die neue API erwartet Unix-Sekunden, keine Datumsstrings unter `from` oder `to`. Eine Sportarten- oder Namenssuche über `sport_type` beziehungsweise `athlete_name` ist im öffentlichen Datenendpunkt nicht implementiert. Solche Auswahlen müssen Clients anhand der gelieferten Daten vornehmen.

## 5. Details und Feldnamen

```http
GET /api/v1/activities/67890?source=strava
```

Die Antwort ist das gespeicherte originale Strava-Detailobjekt, kein selbst berechnetes Analysemodell. Ein Listenobjekt mit `include=summaries` und ein Detailobjekt sind unterschiedlich umfangreich.

| Feld | Bedeutung |
| --- | --- |
| `id` | Activity-ID; Strava liefert sie als JSON-Zahl, zusätzliche Stringfelder können vorhanden sein |
| `athlete.id` | Athlete-ID |
| `name`, `description` | Name und gegebenenfalls Beschreibung |
| `sport_type`, `type` | Originale Sportbezeichnungen, beispielsweise `Run`, `Ride` oder `Swim` |
| `start_date` | Startzeit als ISO-Zeitpunkt, üblicherweise UTC mit `Z` |
| `start_date_local`, `timezone`, `utc_offset` | Zusätzliche lokale Zeitangaben, soweit geliefert |
| `distance` | Meter |
| `moving_time`, `elapsed_time` | Sekunden |
| `total_elevation_gain` | Höhengewinn in Metern |
| `average_speed`, `max_speed` | Meter pro Sekunde |
| `average_heartrate`, `max_heartrate` | Herzfrequenz in Schlägen pro Minute, falls vorhanden |
| `average_watts`, `max_watts`, `weighted_average_watts` | Leistungsangaben in Watt, falls vorhanden |
| `average_cadence` | Originalwert; Bedeutung hängt von der Sportart ab |
| `device_name`, `gear_id`, `calories` | Weitere gegebenenfalls vorhandene Angaben |

Es gibt keine allgemeine Normalisierung auf `title`, `distance_m`, `moving_time_s` oder Sensorobjekte wie `power.average`. Fehlende Werte bleiben entsprechend der ursprünglichen Antwort fehlend oder `null`. Ein fehlendes Feld darf nicht als Nullmessung interpretiert werden.

Falls das originale Detailobjekt `laps` oder `segment_efforts` enthält, können diese Felder ausgewertet werden. Separate neue Routen `/laps` und `/segments` existieren nicht.

## 6. Streams

```http
GET /api/v1/activities/67890/streams?source=strava
```

Die Antwort ist ein Objekt, dessen Schlüssel die originalen Streamnamen sind. Es gibt keine zusätzliche äußere `streams`-, `status`- oder `meta`-Hülle.

Gekürztes Beispiel:

```json
{
  "time": {
    "data": [0, 1, 2],
    "series_type": "distance",
    "original_size": 3,
    "resolution": "high"
  },
  "heartrate": {
    "data": [120, 121, 121],
    "series_type": "distance",
    "original_size": 3,
    "resolution": "high"
  }
}
```

Metadaten wie `series_type`, `original_size` und `resolution` stammen ebenfalls aus der gespeicherten Strava-Antwort. Das Beispiel definiert kein starres Schema für alle Sportarten.

### Unterstützte Streamnamen

| Name | Inhalt / Einheit |
| --- | --- |
| `time` | Sekunden seit Aktivitätsbeginn |
| `distance` | Zurückgelegte Strecke in Metern |
| `latlng` | Koordinatenpaare `[Breitengrad, Längengrad]` |
| `altitude` | Höhe in Metern |
| `heartrate` | Herzfrequenz in Schlägen pro Minute |
| `cadence` | Kadenz, sportabhängige Originalwerte |
| `watts` | Leistung in Watt |
| `temp` | Temperatur in Grad Celsius |
| `velocity_smooth` | Geschwindigkeit in Metern pro Sekunde |
| `moving` | Bewegungsstatus als boolesche Werte |
| `grade_smooth` | Steigung in Prozent |

Es werden nur tatsächlich vorhandene Reihen geliefert. Beispielsweise ist `watts` der Name für Leistung, nicht `power`; Herzfrequenz heißt `heartrate`, nicht `heart_rate`. Nicht jede Aktivität besitzt GPS, Leistung, Herzfrequenz oder Temperatur.

Ein gespeicherter leerer Streambestand kann als HTTP 200 mit `{}` zurückkommen. Das beweist nicht, ob ein Sensor fehlte, keine Berechtigung bestand oder die Quelle keine Streams angeboten hat. Die API ergänzt keine fehlenden Messreihen durch Nullwerte.

Für die Zeitzuordnung `time.data` verwenden und Arraylängen prüfen. Ein Arrayindex ist nicht automatisch eine Sekunde. Die API interpoliert nicht und berechnet keine Ersatzwerte.

**Keine serverseitige Streamauswahl oder Ausschnittfilterung:** Die früheren Parameter `types`, `from_time_s` und `to_time_s` werden nicht ausgewertet. Der neue Endpunkt liefert die gespeicherte Streamantwort; gewünschte Kanäle und Zeitfenster werden im Client ausgewählt.

## 7. Gebündelte Antworten

Mehrere vollständige Details:

```http
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&include=details
```

Antwort: Array der originalen Detailobjekte.

Mehrere Details mit Streams:

```http
GET /api/v1/activities?source=strava&athlete_id=12345&limit=5&include=streams
```

Gekürztes Antwortbeispiel:

```json
[
  {
    "activity": {
      "id": 67890,
      "athlete": {"id": 12345},
      "name": "Beispiellauf"
    },
    "streams": {
      "time": {"data": [0, 1, 2]},
      "heartrate": {"data": [120, 121, 121]}
    }
  }
]
```

`include=streams` enthält die vollständigen Details unter `activity` und die Streamantwort unter `streams`. Die Anzahl der Arrayelemente richtet sich weiterhin nach `limit`.

Ein Bundle benötigt alle angeforderten Dateien für die gewählten Aktivitäten. Fehlen Details oder Streams im Cache, antwortet es mit HTTP 409. Es startet dabei nicht selbst einen Sammelimport. Den fehlenden Bestand über das Dashboard synchronisieren und anschließend erneut abfragen.

## 8. Speicherung, Synchronisierung und Cachemisses

Die Installation speichert Aktivitätsübersichten, Details und Streams dauerhaft ohne zeitgesteuerte Löschung. Der Aktualisierungszeitpunkt dient der erneuten Abfrage bei einem passenden Sync, nicht als Löschdatum. Ein erfolgreich abgerufener neuer Stand ersetzt den bisherigen Stand derselben Aktivität.

Aktuelle Synchronisierung:

- Automatisch alle **15 Minuten** die **neuesten 10 Aktivitäten pro verbundenem Account inklusive Streams**; das Intervall ist administrativ konfigurierbar.
- Ereignisgesteuerte Aktualisierungen über Webhooks laden ebenfalls Streams.
- Ein manueller Vollimport kann die gesamte Historie einschließlich mehr als 1000 Aktivitäten laden. Streams sind im Formular standardmäßig aktiviert.
- Vorhandene gültige Dateien werden wiederverwendet; Rate-Limit-Pausen und Fortschritte werden zentral verwaltet.
- Löschen beziehungsweise Trennen eines Accounts oder gezielte administrative Invalidierung kann gespeicherte Daten und Zugriffsrechte entfernen.

Listenabfragen lesen ausschließlich den vorhandenen Bestand. Sie laden keine unbekannte Historie nach. Abrufe verändern die JSON-Datenwerte nicht und führen keine Trainingsberechnungen aus.

### HTTP 202 bei einzelnen Dateien

Fehlen bei einer berechtigten **Einzelabfrage** Details oder Streams, wird ein Hintergrundjob eingereiht:

```http
HTTP/1.1 202 Accepted
Retry-After: 5
Content-Type: application/json

{"detail":"Cache miss; retrieval queued"}
```

Der Client soll mindestens die angegebene Zeit warten und denselben GET erneut versuchen. Nur HTTP 200 enthält die eigentlichen Daten. Bei wiederholtem HTTP 202 den Zustand im Dashboard prüfen und keine enge Polling-Schleife starten. Rate-Limits können die Bereitstellung verzögern.

Der Abruf selbst führt keinen synchronen Strava-Request im HTTP-Handler aus. Ein Teamzugang kann auf diesem Weg keine nicht freigegebenen Aktivitäten nachladen.

## 9. Unabhängiges Projektarchiv

Das Projektarchiv ist vom Strava-Cache getrennt. Für seine Aktivitäten gilt:

```http
GET /api/v1/activities?source=project&limit=5
```

Aktivitätslisten werden aus freigegebenen JSON-Dateien gelesen, die entweder ein Array oder ein Objekt mit `activities:[...]` enthalten. Ein Aktivitätsobjekt benötigt `id`. Der Athletenfilter verwendet `athlete_id` oder `athlete.id`, der Zeitfilter `start_date`.

Projektobjekte werden nicht automatisch in Strava-Objekte umgewandelt. `include` beeinflusst diese Projektobjekte derzeit nicht. FIT, TCX und GPX werden nicht automatisch in die JSON-Aktivitätsliste konvertiert.

Originaldateien auflisten:

```http
GET /api/v1/archive
```

Antwort: Array mit `id`, `name`, `size`, `sha256`, `released` und `created`. `created` ist ein Unix-Zeitstempel. Ein Admin-API-Key sieht zusätzlich nicht freigegebene Dateien.

Originaldatei herunterladen:

```http
GET /api/v1/archive/{id}
```

Das Ergebnis sind die Originalbytes im passenden Dateiformat, nicht zwingend JSON. Für Teamzugänge gelten getrennte Rechte:

| Recht | Verwendung |
| --- | --- |
| `archive:read` | Dateiübersicht |
| `archive:download` | Originaldownload |
| `archive:activities` | JSON-Projektaktivitäten |

Diese Rechte sind von Strava-Aktivitätsfreigaben unabhängig.

## 10. Healthcheck und Fehlerantworten

```http
GET /health
```

Erfolgsantwort:

```json
{"status":"ok"}
```

Ein erfolgreicher Healthcheck bestätigt den API-/Datenbankzugriff. Er bestätigt weder einen verbundenen Strava-Account noch eine vollständige Historie oder eine Aktivitätsfreigabe.

| HTTP-Status | Bedeutung / Reaktion |
| --- | --- |
| 200 | Erfolgreiche Datenantwort; `[]` oder `{}` sind möglich |
| 202 | Einzeldatei fehlt, Abrufjob eingereiht; `Retry-After` beachten |
| 400 | Ungültige Anfrage, etwa bei OAuth oder Webhook-Verifizierung |
| 401 | API-Token fehlt, ist ungültig oder deaktiviert |
| 403 | Keine passende Freigabe, falsche Rolle oder fehlendes Projektarchiv-Recht |
| 404 | Aktivität/Datei nicht vorhanden oder für diesen Zugriff nicht freigegeben; auch nicht vorhandene Routen |
| 409 | Angeforderte Bundle-Dateien fehlen oder ein Accountzustand erfordert eine Aktion |
| 422 | Ungültige Werte bekannter Parameter, beispielsweise `limit=0` |
| 429 | Rate-Limit-Antwort; gegebenenfalls `Retry-After` beachten |
| 500 | Interner Fehler |
| 503 | Dienst beziehungsweise benötigte Komponente vorübergehend nicht verfügbar |

Bei Teamzugängen kann schon die Strava-Listenabfrage HTTP 403 liefern, wenn keinerlei passende Accountfreigabe existiert. Bestehen andere Freigaben, ist eine nicht freigegebene einzelne Activity-ID mit HTTP 404 geschützt.

Die neue API besitzt keine einheitliche alte Fehlerhülle `error.code` / `error.details`. Häufig ist der Body:

```json
{"detail":"Keine Aktivitaetsfreigabe fuer diesen Zugang."}
```

Validierungsfehler können ein Array unter `detail` enthalten. Einige Antworten enthalten stattdessen einen String unter `error`. Zuerst den HTTP-Status auswerten und Fehlertexte nicht als Aktivitätsobjekte behandeln.

Nicht unterstützte Queryparameter werden gegebenenfalls ignoriert und erzeugen nicht zwingend HTTP 422. Alte Namen wie `sport_type`, `athlete_name`, `from`, `to` oder `types` daher nicht als funktionierende Filter voraussetzen.

## 11. Komprimierung und Übertragung

Der öffentliche Caddy-Reverse-Proxy übernimmt gzip beziehungsweise zstd entsprechend `Accept-Encoding`. Die Anwendung komprimiert dieselbe Antwort nicht zusätzlich.

Mit curl eine unterstützte Komprimierung anfordern und automatisch dekomprimieren:

```cmd
curl.exe --compressed -sS -H "Authorization: Bearer %TOKEN%" "%API%/activities?source=strava&limit=5&include=streams"
```

Welche Verfahren verfügbar sind, hängt auch vom curl-Build ab. Die dekomprimierten Datenwerte bleiben unverändert. Für große Antworten Seitengröße und Timeout passend wählen; es wird kein Minuten dauernder synchroner Browser-Scrape mehr ausgeführt.

Eine Streamingantwort erst nach vollständigem Download und erfolgreicher JSON-Prüfung verarbeiten. Bei einem Verbindungsabbruch oder einer während des Abrufs zurückgenommenen Freigabe kann eine Antwort unvollständig bleiben, obwohl bereits HTTP 200 übertragen wurde.

## 12. Administration und Infrastruktur-Routen

**Dashboard:** `https://strava-api.x105ghm.com`

Die Verwaltungs-API unter `/admin/api/*` verwendet einen eigenen Administratorlogin mit serverseitiger Session. Schreibende Aufrufe benötigen zusätzlich `X-CSRF-Token` und gegebenenfalls `confirm:true`. Normale API-Tokens reichen dafür nicht aus.

| Methode / Route | Zweck |
| --- | --- |
| `POST /admin/api/auth/login`, `GET /admin/api/auth/session`, `POST /admin/api/auth/logout` | Anmeldung, Session/CSRF und Abmeldung |
| `GET /admin/api/accounts` | Verbundene Accounts und Status |
| `GET/POST /admin/api/team`, `PATCH /admin/api/team/{id}`, `POST /admin/api/team/{id}/rotate` | Teamzugänge und Rechte |
| `GET /admin/api/sharing` | Accounts, Empfänger und Freigabeübersicht |
| `GET /admin/api/sharing/activities` | Aktivitätsauswahl mit Suche und Pagination |
| `GET/POST /admin/api/sharing/grants` | Freigaben anzeigen und anlegen |
| `DELETE /admin/api/sharing/grants/{id}` | Eine Regel zurücknehmen |
| `POST /admin/api/sharing/revoke` | Passende ausgewählte oder alle Regeln eines Empfängers/Accounts entfernen |
| `GET/POST /admin/api/sync` | Aufträge anzeigen und Synchronisierung starten |
| `POST /admin/api/sync/{id}/{pause,resume,cancel,retry}` | Synchronisierungsauftrag steuern |
| `GET /admin/api/limits` | Beobachtete Strava-Limits |
| `GET/PUT /admin/api/settings` | Anwendungseinstellungen und schreibbare Secretfelder |
| `GET /admin/api/storage` | Speicher und Projektarchiv |
| `GET /admin/api/dashboard`, `/traffic`, `/system`, `/network` | Überwachung |

Beispielbody für eine Personenfreigabe; `recipient_ids` enthält die interne Teamzugangs-ID, keine Athlete-ID:

```json
{
  "recipient_ids": [2],
  "athlete_id": 12345,
  "all_activities": false,
  "activity_ids": [67890],
  "confirm": true
}
```

`recipient_ids:[0]` bedeutet ganzes Team. Für den vollständigen Account `all_activities:true` und ein leeres `activity_ids` verwenden.

Beispielbody für einen Vollimport beider Accounts:

```json
{
  "slots": [1, 2],
  "limit": null,
  "streams": true,
  "mode": "all"
}
```

`slots` sind die internen Accountnummern. `limit:null` startet einen unbegrenzten Import; ein begrenzter Dashboard-Auftrag verwendet standardmäßig 10 Aktivitäten und Streams. Das Seitenmaximum des Daten-GETs bleibt davon unabhängig.

`/auth/strava/callback` und `/webhooks/strava` dienen ausschließlich OAuth beziehungsweise Strava-Webhooks. Sie sind keine Endpunkte zum Abrufen von Trainingsdaten. Der öffentlich vorgeschaltete Proxy sperrt die früheren Verwaltungsrouten auf dem Datenserver wie `/admin/sync` und `/admin/accounts`; dafür die geschützte Dashboard-Verwaltung verwenden.

## 13. Umstellung von der alten API

| Bisherige Verwendung | Neue Verwendung |
| --- | --- |
| `https://sport.x105ghm.com/api/v1` | `https://strava-api.x105ghm.com/api/v1` |
| `GET /athletes/{id}/activities` | `GET /activities?source=strava&athlete_id={id}` |
| Äußeres Feld `activities` | Direkt das zurückgegebene JSON-Array verwenden |
| `title`, `distance_m`, `moving_time_s` | `name`, `distance`, `moving_time` |
| `athlete_id` im normalisierten Objekt | In Strava-Objekten `athlete.id` auswerten |
| `start_time` | `start_date`; lokale Angaben gesondert behandeln |
| `power.average`, `heart_rate.average` | Gegebenenfalls `average_watts`, `average_heartrate` |
| Streamhülle mit `status`, `streams`, `meta` | Direktes Objekt mit originalen Streamnamen |
| `power`, `heart_rate`, `gps` | `watts`, `heartrate`, `latlng` |
| `speed`, `grade`, `temperature` | `velocity_smooth`, `grade_smooth`, `temp` |
| `from` / `to` als Datum | `after` / `before` als Unix-Sekunden |
| `types` und Stream-Zeitfilter | Gewünschte Reihen/Ausschnitte im Client auswählen |
| `GET /athletes/search`, `GET /athletes/{id}` | Keine entsprechenden öffentlichen neuen Routen |
| Separate `/segments`- und `/laps`-Routen | Gegebenenfalls Felder im vollständigen Detailobjekt auswerten |
| Activity-/Athleten-`/analytics` | Eigene Auswertung der gelieferten Daten im Client |
| `POST /athletes/{id}/sync` und `GET /sync/jobs/{id}` | Geschützte Dashboard-Verwaltung; keine Team-Syncsteuerung |
| `source_busy`, `history_complete` und alte `meta`-Modelle | Nicht Bestandteil des neuen Datenvertrags |

<<<<<<< HEAD
Der neue Server stellt gespeicherte Rohdaten bereit. Er liefert keine berechneten Wochenübersichten, normalisierten Sensorstatusmodelle oder automatisch erzeugten Trainingsanalysen.
=======
Der neue Server stellt gespeicherte Rohdaten bereit. Er liefert keine berechneten Wochenübersichten, normalisierten Sensorstatusmodelle oder automatisch erzeugten Trainingsanalysen.
>>>>>>> origin/main
