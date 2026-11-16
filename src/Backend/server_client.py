# =====================================================
#   Autor:                 Moritz
#   Erstellungsdatum:      16.11.2026
#   Zuletzt bearbeitet:    16.11.2026
#   Beschreibung:          Funktionen zur Kommunikation mit dem Strava-API-Server
#   Datei:                 server_client.py
# =====================================================



"""
Das Modul liefert API-Antworten als Dictionaries bzw. Listen zurueck.
Die Umwandlung in die Klassen aus datenmodell.py erfolgt spaeter in
aktivitaeten_lader.py.
"""

import json
from pathlib import Path
from typing import Any

import httpx


# ============================================================
# EINSTELLUNGEN
# ============================================================

DEFAULT_ATHLETE_ID = 123819809
DEFAULT_BATCH_SIZE = 25
DEFAULT_TIMEOUT = 120.0


# ============================================================
# FEHLERKLASSEN
# ============================================================

class APIError(RuntimeError):
    """Fehler bei einem API-Aufruf; enthaelt bei HTTP-Fehlern Zusatzinfos."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        endpoint: str | None = None,
        response_text: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.endpoint = endpoint
        self.response_text = response_text


class APINotReadyError(APIError):
    """Der Server verarbeitet einen Auftrag noch (HTTP 202)."""

    def __init__(self, message: str, retry_after: str | None = None, **kwargs: Any):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


# ============================================================
# KONFIGURATION UND API-HILFSFUNKTIONEN
# ============================================================

def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Liest base_url und api_key aus config/api-test.json.

    Ohne config_path wird vom Ordner dieser Datei aus in den Elternordnern
    nach dem config-Ordner gesucht.
    """
    if config_path is not None:
        path = Path(config_path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Konfigurationsdatei nicht gefunden: {path}")
        with path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    else:
        config = None
        for folder in (Path(__file__).resolve().parent, *Path(__file__).resolve().parents):
            candidate = folder / "config" / "api-test.json"
            if candidate.is_file():
                with candidate.open("r", encoding="utf-8") as file:
                    config = json.load(file)
                break
        if config is None:
            raise FileNotFoundError("config/api-test.json wurde nicht gefunden.")

    if not isinstance(config, dict):
        raise ValueError("Die API-Konfiguration muss ein JSON-Objekt sein.")

    base_url = config.get("base_url")
    api_key = config.get("api_key")
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("In config/api-test.json fehlt 'base_url'.")
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("In config/api-test.json fehlt 'api_key'.")

    return {"base_url": base_url.rstrip("/"), "api_key": api_key}


def _request_json(
    path: str,
    params: dict[str, Any],
    *,
    config_path: str | Path | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    empty_statuses: tuple[int, ...] = (),
) -> Any:
    """Fuehrt einen GET-Aufruf aus und prueft Statuscode und JSON-Antwort."""
    config = load_config(config_path)
    url = f"{config['base_url']}{path}"

    try:
        with httpx.Client(
            headers={"X-API-Key": config["api_key"], "Accept": "application/json"},
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
        ) as client:
            response = client.get(url, params=params)
    except httpx.RequestError as error:
        raise APIError(f"Verbindungsfehler bei {path}: {error}", endpoint=path) from error

    if response.status_code in empty_statuses:
        return {}

    if response.status_code == 202:
        raise APINotReadyError(
            f"Der API-Auftrag fuer {path} wird noch verarbeitet (HTTP 202).",
            retry_after=response.headers.get("Retry-After"),
            status_code=response.status_code,
            endpoint=path,
            response_text=response.text[:2000],
        )

    if response.status_code != 200:
        raise APIError(
            f"API-Aufruf fehlgeschlagen: {path} (HTTP {response.status_code}).",
            status_code=response.status_code,
            endpoint=path,
            response_text=response.text[:2000],
        )

    try:
        return response.json()
    except json.JSONDecodeError as error:
        raise APIError(
            f"Die API lieferte fuer {path} kein gueltiges JSON.",
            status_code=response.status_code,
            endpoint=path,
            response_text=response.text[:2000],
        ) from error


def _extract_activities(data: Any) -> list[dict[str, Any]]:
    """Liest Aktivitaeten aus den gaengigen Listen-Antwortformaten."""
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict) and item.get("id") is not None]

    if isinstance(data, dict):
        for key in ("activities", "data", "items", "results"):
            if isinstance(data.get(key), list):
                return _extract_activities(data[key])

    raise APIError("Die API-Antwort der Aktivitaetsliste hat ein unbekanntes Format.")


# ============================================================
# OEFFENTLICHE API-FUNKTIONEN
# ============================================================

def get_next_activities(
    offset: int = 0,
    limit: int = DEFAULT_BATCH_SIZE,
    athlete_id: int = DEFAULT_ATHLETE_ID,
    config_path: str | Path | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> tuple[list[dict[str, Any]], int, bool]:
    """Laedt eine Seite mit Aktivitaets-Grunddaten.

    Rueckgabe: (aktivitaeten, next_offset, has_more). Die vollstaendigen
    Summary-Dictionaries bleiben erhalten, inklusive optionaler Felder wie
    average_heartrate, average_watts oder weighted_average_watts, sofern
    der Server diese mitsendet.

    Fuer die naechste Seite wird next_offset erneut an diese Funktion
    uebergeben. Der Offset wird nicht global im Modul gespeichert.
    """
    if offset < 0:
        raise ValueError("offset darf nicht negativ sein.")
    if limit < 1:
        raise ValueError("limit muss mindestens 1 sein.")
    if athlete_id < 1:
        raise ValueError("athlete_id muss eine positive Zahl sein.")

    data = _request_json(
        "/api/v1/activities",
        {
            "source": "strava",
            "athlete_id": athlete_id,
            "limit": limit,
            "offset": offset,
            "include": "summaries",
        },
        config_path=config_path,
        timeout=timeout,
    )
    activities = _extract_activities(data)

    next_offset = offset + len(activities)
    # Bei exakt voller Seite kann noch eine weitere Seite existieren.
    has_more = len(activities) == limit
    return activities, next_offset, has_more


def get_activity_details(
    activity_id: int,
    config_path: str | Path | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Laedt die zusaetzlichen Detaildaten einer einzelnen Aktivitaet."""
    if activity_id < 1:
        raise ValueError("activity_id muss eine positive Zahl sein.")

    data = _request_json(
        f"/api/v1/activities/{activity_id}",
        {"source": "strava"},
        config_path=config_path,
        timeout=timeout,
    )

    # Einige API-Antworten verpacken den Datensatz in activity oder data.
    if isinstance(data, dict):
        for key in ("activity", "data"):
            if isinstance(data.get(key), dict):
                return data[key]
        return data

    raise APIError(f"Detailantwort fuer Aktivitaet {activity_id} ist kein Objekt.")


def get_activity_streams(
    activity_id: int,
    config_path: str | Path | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, Any] | list[Any]:
    """Laedt die Messreihen (Streams) einer einzelnen Aktivitaet.

    HTTP 404/409 bedeutet bei diesem Endpunkt, dass keine Streams verfuegbar
    sind. In diesem Fall wird ein leeres Dictionary zurueckgegeben.
    """
    if activity_id < 1:
        raise ValueError("activity_id muss eine positive Zahl sein.")

    data = _request_json(
        f"/api/v1/activities/{activity_id}/streams",
        {"source": "strava"},
        config_path=config_path,
        timeout=timeout,
        empty_statuses=(404, 409),
    )

    if isinstance(data, dict):
        streams = data.get("streams", data)
        if isinstance(streams, (dict, list)):
            return streams
    elif isinstance(data, list):
        return data

    raise APIError(f"Stream-Antwort fuer Aktivitaet {activity_id} hat ein unbekanntes Format.")
