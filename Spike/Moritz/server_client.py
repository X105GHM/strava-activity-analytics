
import json
import time
from pathlib import Path
from collections import Counter

import httpx


# ============================================================
# EINSTELLUNGEN
# ============================================================

ATHLETE_ID = 123819809
PAGE_SIZE = 1000

# Fortschritt nach jeweils 25 Aktivitäten anzeigen
PROGRESS_INTERVAL = 25


# ============================================================
# KONFIGURATION
# ============================================================

def load_config():
    current = Path(__file__).resolve().parent

    for folder in [current, *current.parents]:
        config_file = folder / "config" / "api-test.json"

        if config_file.exists():
            with open(config_file, "r", encoding="utf-8") as file:
                return json.load(file)

    raise FileNotFoundError(
        "config/api-test.json wurde nicht gefunden."
    )


# ============================================================
# AKTIVITÄTEN AUS LISTENANTWORT LESEN
# ============================================================

def extract_activities(data):
    if isinstance(data, list):
        return [
            item for item in data
            if isinstance(item, dict) and item.get("id") is not None
        ]

    if isinstance(data, dict):
        for key in ("activities", "data", "items", "results"):
            if isinstance(data.get(key), list):
                return extract_activities(data[key])

    return []


# ============================================================
# MESSPUNKTE ZÄHLEN
# ============================================================

def count_streams(data):
    """
    Zählt die tatsächlich gelieferten Streams und Messpunkte.
    """

    if not isinstance(data, dict):
        return 0, 0, {}

    streams = data.get("streams", data)

    if not isinstance(streams, dict):
        return 0, 0, {}

    stream_count = 0
    point_count = 0
    stream_details = {}

    for name, content in streams.items():

        if isinstance(content, dict):
            values = content.get("data")

        elif isinstance(content, list):
            values = content

        else:
            values = None

        if isinstance(values, list):
            count = len(values)
            stream_count += 1
            point_count += count
            stream_details[name] = count

    return stream_count, point_count, stream_details


# ============================================================
# HAUPTPROGRAMM
# ============================================================

def main():

    print("=" * 75)
    print("STRAVA - VOLLSTÄNDIGER DOWNLOAD-BENCHMARK")
    print("=" * 75)

    config = load_config()

    base_url = config["base_url"].rstrip("/")
    api_key = config["api_key"]

    headers = {
        "X-API-Key": api_key,
        "Accept": "application/json",
    }

    client = httpx.Client(
        headers=headers,
        timeout=120.0,
        follow_redirects=False,
        trust_env=False,
    )

    total_start = time.perf_counter()

    # --------------------------------------------------------
    # ZÄHLER
    # --------------------------------------------------------

    activities = []
    seen_ids = set()

    total_bytes = 0
    list_bytes = 0
    detail_bytes = 0
    stream_bytes = 0

    detail_success = 0
    stream_success = 0

    detail_errors = Counter()
    stream_errors = Counter()

    total_streams = 0
    total_points = 0

    stream_names = Counter()
    stream_points = Counter()

    activity_times = []
    failed_activities = []

    stop_download = False

    # --------------------------------------------------------
    # 1. ALLE AKTIVITÄTEN ABRUFEN
    # --------------------------------------------------------

    print("\n1. LADE AKTIVITÄTSLISTE")
    print("-" * 75)

    offset = 0
    page_number = 0

    while True:

        page_number += 1

        params = {
            "source": "strava",
            "athlete_id": ATHLETE_ID,
            "limit": PAGE_SIZE,
            "offset": offset,
            "include": "summaries",
        }

        url = f"{base_url}/api/v1/activities"

        try:
            response = client.get(url, params=params)

        except httpx.RequestError as error:
            print("Fehler beim Laden der Aktivitätsliste:", error)
            break

        page_bytes = len(response.content)
        total_bytes += page_bytes
        list_bytes += page_bytes

        print(
            f"Seite {page_number}: HTTP {response.status_code}, "
            f"{page_bytes:,} Bytes"
        )

        if response.status_code != 200:
            print("Antwort:", response.text[:1000])
            break

        try:
            page_data = response.json()
        except json.JSONDecodeError:
            print("Aktivitätsliste enthält kein gültiges JSON.")
            break

        page_activities = extract_activities(page_data)

        new_count = 0

        for activity in page_activities:
            activity_id = activity.get("id")

            if activity_id not in seen_ids:
                seen_ids.add(activity_id)
                activities.append(activity)
                new_count += 1

        print(
            f"  Aktivitäten auf Seite: {len(page_activities)}, "
            f"neu übernommen: {new_count}"
        )

        if not page_activities or len(page_activities) < PAGE_SIZE:
            break

        if new_count == 0:
            print("Keine neuen Aktivitäten gefunden. Pagination gestoppt.")
            break

        offset += PAGE_SIZE

    print("\nGefundene Aktivitäten insgesamt:", len(activities))

    if not activities:
        print("Keine Aktivitäten gefunden. Test wird beendet.")
        client.close()
        return

    # --------------------------------------------------------
    # 2. DETAILS UND STREAMS ALLER AKTIVITÄTEN
    # --------------------------------------------------------

    print("\n2. LADE DETAILS UND STREAMS")
    print("-" * 75)

    download_start = time.perf_counter()

    for index, activity in enumerate(activities, start=1):

        activity_id = activity["id"]
        activity_name = activity.get("name", "Unbekannt")

        activity_start = time.perf_counter()

        detail_url = (
            f"{base_url}/api/v1/activities/{activity_id}"
        )

        stream_url = (
            f"{base_url}/api/v1/activities/{activity_id}/streams"
        )

        params = {"source": "strava"}

        # ----------------------------------------------------
        # DETAILDATEN
        # ----------------------------------------------------

        try:
            detail_response = client.get(
                detail_url,
                params=params,
            )

            size = len(detail_response.content)
            total_bytes += size
            detail_bytes += size

            if detail_response.status_code == 200:
                detail_success += 1

            else:
                detail_errors[detail_response.status_code] += 1
                failed_activities.append(
                    (activity_id, "Details", detail_response.status_code)
                )

                if detail_response.status_code == 429:
                    stop_download = True

        except httpx.RequestError:
            detail_errors["Verbindungsfehler"] += 1
            failed_activities.append(
                (activity_id, "Details", "Verbindungsfehler")
            )

        # ----------------------------------------------------
        # ALLE VERFÜGBAREN STREAMS
        # ----------------------------------------------------

        try:
            stream_response = client.get(
                stream_url,
                params=params,
            )

            size = len(stream_response.content)
            total_bytes += size
            stream_bytes += size

            if stream_response.status_code == 200:

                stream_success += 1

                try:
                    stream_data = stream_response.json()

                    number_streams, number_points, details = (
                        count_streams(stream_data)
                    )

                    total_streams += number_streams
                    total_points += number_points

                    for name, points in details.items():
                        stream_names[name] += 1
                        stream_points[name] += points

                except json.JSONDecodeError:
                    stream_errors["Ungültiges JSON"] += 1
                    failed_activities.append(
                        (activity_id, "Streams", "Ungültiges JSON")
                    )

            else:
                stream_errors[stream_response.status_code] += 1
                failed_activities.append(
                    (activity_id, "Streams", stream_response.status_code)
                )

                if stream_response.status_code == 429:
                    stop_download = True

        except httpx.RequestError:
            stream_errors["Verbindungsfehler"] += 1
            failed_activities.append(
                (activity_id, "Streams", "Verbindungsfehler")
            )

        activity_elapsed = time.perf_counter() - activity_start
        activity_times.append(activity_elapsed)

        # ----------------------------------------------------
        # FORTSCHRITT
        # ----------------------------------------------------

        if (
            index % PROGRESS_INTERVAL == 0
            or index == len(activities)
        ):

            elapsed = time.perf_counter() - download_start
            speed = total_bytes / (1024 * 1024) / max(elapsed, 0.001)

            print(
                f"[{index}/{len(activities)}] "
                f"{activity_name[:35]:35} "
                f"| Streams erfolgreich: {stream_success} "
                f"| Daten: {total_bytes / 1024 / 1024:.2f} MB "
                f"| Zeit: {elapsed:.1f} s "
                f"| Durchsatz: {speed:.3f} MB/s"
            )

        if stop_download:
            print("\nHTTP 429: Server meldet eine Rate-Limit-Pause.")
            print("Der Download wird vorsichtshalber beendet.")
            break

    client.close()

    # --------------------------------------------------------
    # 3. GESAMTERGEBNIS
    # --------------------------------------------------------

    total_elapsed = time.perf_counter() - total_start
    download_elapsed = time.perf_counter() - download_start

    total_mb = total_bytes / (1024 * 1024)

    print("\n")
    print("=" * 75)
    print("GESAMTBERICHT")
    print("=" * 75)

    print("\nAKTIVITÄTEN")
    print("-" * 75)
    print("Aktivitäten gefunden:", len(activities))
    print("Details erfolgreich:", detail_success)
    print("Streams erfolgreich:", stream_success)
    print(
        "Nicht vollständig heruntergeladene Aktivitäten:",
        len(failed_activities),
    )

    print("\nDATEN")
    print("-" * 75)
    print(f"Aktivitätslisten: {list_bytes / 1024 / 1024:.3f} MB")
    print(f"Details:          {detail_bytes / 1024 / 1024:.3f} MB")
    print(f"Streams:          {stream_bytes / 1024 / 1024:.3f} MB")
    print(f"Gesamt:           {total_mb:.3f} MB")
    print(f"Gesamt:           {total_bytes:,} Bytes")

    print("\nMESSPUNKTE")
    print("-" * 75)
    print("Streams insgesamt:", total_streams)
    print("Messpunkte insgesamt:", f"{total_points:,}")

    print("\nMESSPUNKTE NACH STREAM")
    print("-" * 75)

    for name in sorted(stream_points):
        print(
            f"{name:20} "
            f"{stream_points[name]:>12,} Messpunkte "
            f"({stream_names[name]} Aktivitäten)"
        )

    print("\nZEIT")
    print("-" * 75)
    print(f"Downloadzeit:       {download_elapsed:.2f} Sekunden")
    print(f"Gesamtlaufzeit:     {total_elapsed:.2f} Sekunden")

    if download_elapsed > 0:
        print(
            "Durchschnittlicher Durchsatz:",
            f"{total_mb / download_elapsed:.3f} MB/s",
        )

    if activity_times:
        print(
            "Durchschnitt pro Aktivität:",
            f"{sum(activity_times) / len(activity_times):.3f} Sekunden",
        )

    print("\nFEHLER UND FEHLENDE DATEN")
    print("-" * 75)

    print("Detail-Fehler:", dict(detail_errors))
    print("Stream-Fehler:", dict(stream_errors))

    if failed_activities:
        print("\nErste 30 betroffene Aktivitäten:")

        for activity_id, kind, status in failed_activities[:30]:
            print(
                f"Aktivität {activity_id} | {kind} | {status}"
            )

    if stop_download:
        print("\nERGEBNIS: TEST WEGEN HTTP 429 VORZEITIG BEENDET.")
    elif failed_activities:
        print("\nERGEBNIS: DOWNLOAD BEENDET, ABER NICHT ALLE DATEN ERFOLGREICH.")
    else:
        print("\nERGEBNIS: ALLE ANGEFORDERTEN DOWNLOADS ERFOLGREICH.")

    print("\nEs wurden keine Aktivitätsdaten dauerhaft gespeichert.")
    print("=" * 75)


if __name__ == "__main__":
    main()
