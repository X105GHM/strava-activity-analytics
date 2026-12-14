# =====================================================
#   Autor:                 Moritz
#   Erstellungsdatum:      16.11.2026
#   Zuletzt bearbeitet:    17.11.2026
#   Beschreibung:          Wandelt rohe Strava-API-Daten in Objekte aus datenmodell.py um
#   Datei:                 aktivitaeten_service.py
# =====================================================

"""
Lädt Aktivitäten über server_client.py und wandelt die API-Antworten in
Objekte aus datenmodell.py um. Details und Streams werden bei Bedarf
nachgeladen; aus den Streams entstehen die Messpunkte einer Aktivität.

KI-Hinweis: Dieser Code wurde mit Unterstützung von ChatGPT überarbeitet.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from ..api.server_client import (
    DEFAULT_ATHLETE_ID,
    DEFAULT_BATCH_SIZE,
    get_activity_details,
    get_activity_streams,
    get_next_activities,
)
from ..modelle.datenmodell import (
    Aktivitaet,
    LandAktivitaet,
    LandMesspunkt,
    LaufAktivitaet,
    LaufMesspunkt,
    Messpunkt,
    RadAktivitaet,
    RadMesspunkt,
    SchwimmAktivitaet,
    SchwimmMesspunkt,
)


class DataMappingError(ValueError):
    """Eine API-Antwort kann nicht sinnvoll ins Datenmodell umgewandelt werden."""


# Strava-Sportarten, die wir eindeutig einer vorhandenen Klasse zuordnen koennen.
_RAD_SPORTS = {
    "ride",
    "virtualride",
    "ebikeride",
    "emountainbikeride",
    "mountainbikeride",
    "gravelride",
    "roadbikeride",
    "handcycleride",
}
_LAUF_SPORTS = {"run", "trailrun", "virtualrun"}
_SCHWIMM_SPORTS = {"swim", "poolswim", "openwaterswim"}
_LAND_SPORTS = {
    "hike",
    "walk",
    "alpine ski",
    "alpineski",
    "backcountryski",
    "nordicski",
    "snowboard",
    "snowshoe",
    "rowing",
    "canoeing",
    "kayaking",
    "standuppaddling",
    "inlineskate",
}


def _sport_key(value: Any) -> str:
    """Vereinheitlicht Sportarten-Schreibweisen fuer den Klassenvergleich."""
    return "".join(character for character in str(value or "").lower() if character.isalnum())


def _optional_float(value: Any, field_name: str) -> float | None:
    """Wandelt vorhandene Zahlenwerte um; fehlende Werte bleiben None."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise DataMappingError(f"Feld '{field_name}' ist keine Zahl: {value!r}") from error


def _number(value: Any, field_name: str, default: float = 0.0) -> float:
    parsed = _optional_float(value, field_name)
    return default if parsed is None else parsed


def _optional_int(value: Any, field_name: str) -> int | None:
    parsed = _optional_float(value, field_name)
    return None if parsed is None else int(round(parsed))


def _optional_bool(value: Any, field_name: str) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes", "ja"}:
            return True
        if normalized in {"false", "0", "no", "nein"}:
            return False
    raise DataMappingError(f"Feld '{field_name}' ist kein boolescher Wert: {value!r}")


def _parse_datetime(value: Any, field_name: str = "start_date") -> datetime:
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str) or not value.strip():
        raise DataMappingError(f"Pflichtfeld '{field_name}' fehlt oder ist kein Datum.")
    try:
        # Python erwartet fuer UTC-Offsets +00:00 statt des ISO-Suffixes Z.
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as error:
        raise DataMappingError(f"Feld '{field_name}' enthaelt ein ungueltiges Datum: {value!r}") from error


def _get_athlete_id(data: dict[str, Any], fallback: int) -> int:
    athlete = data.get("athlete")
    athlete_id = data.get("athlete_id")
    if athlete_id is None and isinstance(athlete, dict):
        athlete_id = athlete.get("id")
    if athlete_id is None:
        athlete_id = fallback
    try:
        return int(athlete_id)
    except (TypeError, ValueError) as error:
        raise DataMappingError(f"Athleten-ID ist ungueltig: {athlete_id!r}") from error


def _build_activity(data: dict[str, Any], default_athlete_id: int) -> Aktivitaet:
    """Erstellt die zum Sport passende Aktivitaetsklasse aus einem API-Datensatz."""
    try:
        activity_id = int(data.get("id", data.get("activity_id")))
    except (TypeError, ValueError) as error:
        raise DataMappingError("Aktivitaetsdatensatz enthaelt keine gueltige ID.") from error

    sport_type = str(data.get("sport_type") or data.get("type") or "Unknown")
    key = _sport_key(sport_type)

    common = {
        "activity_id": activity_id,
        "athlete_id": _get_athlete_id(data, default_athlete_id),
        "name": str(data.get("name") or ""),
        "sport_type": sport_type,
        "start_date": _parse_datetime(data.get("start_date") or data.get("start_date_local")),
        "timezone": str(data.get("timezone") or ""),
        "distance_m": _number(data.get("distance"), "distance"),
        "moving_time_s": int(round(_number(data.get("moving_time"), "moving_time"))),
        "elapsed_time_s": int(round(_number(data.get("elapsed_time"), "elapsed_time"))),
        "total_elevation_gain_m": _number(data.get("total_elevation_gain"), "total_elevation_gain"),
        "average_speed_m_s": _number(data.get("average_speed"), "average_speed"),
        "max_speed_m_s": _number(data.get("max_speed"), "max_speed"),
        "average_heartrate_bpm": _optional_float(data.get("average_heartrate"), "average_heartrate"),
        "max_heartrate_bpm": _optional_float(data.get("max_heartrate"), "max_heartrate"),
        "calories": _optional_float(data.get("calories"), "calories"),
        "average_temp_c": _optional_float(data.get("average_temp"), "average_temp"),
    }

    if key in _SCHWIMM_SPORTS:
        return SchwimmAktivitaet(**common)

    if key in _RAD_SPORTS:
        activity_class = RadAktivitaet
    elif key in _LAUF_SPORTS:
        activity_class = LaufAktivitaet
    elif key in {_sport_key(value) for value in _LAND_SPORTS}:
        activity_class = LandAktivitaet
    else:
        return Aktivitaet(**common)

    return activity_class(
        **common,
        elev_high_m=_optional_float(data.get("elev_high"), "elev_high"),
        elev_low_m=_optional_float(data.get("elev_low"), "elev_low"),
        average_cadence=_optional_float(data.get("average_cadence"), "average_cadence"),
        average_watts=_optional_float(data.get("average_watts"), "average_watts"),
        max_watts=_optional_float(data.get("max_watts"), "max_watts"),
        weighted_average_watts=_optional_float(data.get("weighted_average_watts"), "weighted_average_watts"),
        kilojoules=_optional_float(data.get("kilojoules"), "kilojoules"),
        device_watts=_optional_bool(data.get("device_watts"), "device_watts"),
    )


def lade_aktivitaeten(
    offset: int = 0,
    limit: int = DEFAULT_BATCH_SIZE,
    athlete_id: int = DEFAULT_ATHLETE_ID,
    config_path: str | Path | None = None,
    timeout: float = 120.0,
) -> tuple[list[Aktivitaet], int, bool]:
    """Laedt eine Seite Aktivitaeten als Datenmodell-Klassen, noch ohne Streams.

    Rueckgabe: (aktivitaeten, next_offset, has_more).
    Den Offset verwaltet das aufrufende Frontend.
    """
    raw_activities, next_offset, has_more = get_next_activities(
        offset=offset,
        limit=limit,
        athlete_id=athlete_id,
        config_path=config_path,
        timeout=timeout,
    )
    activities = [_build_activity(item, athlete_id) for item in raw_activities]
    return activities, next_offset, has_more


def lade_aktivitaetsdetails(
    aktivitaet: Aktivitaet | int,
    config_path: str | Path | None = None,
    timeout: float = 120.0,
    *,
    athlete_id: int = DEFAULT_ATHLETE_ID,
) -> Aktivitaet:
    """Laedt die Detaildaten einer Aktivitaet.

    Es gibt zwei Nutzungsmoeglichkeiten:
    - Ein Aktivitaetsobjekt uebergeben: Das vorhandene Objekt wird ergaenzt
      und dasselbe Objekt wird zurueckgegeben.
    - Eine Aktivitaets-ID uebergeben: Ein neues, mit Details befuelltes
      Datenmodell-Objekt wird erstellt und zurueckgegeben.

    Messpunkte/Streams werden hier bewusst noch nicht geladen.
    """
    if isinstance(aktivitaet, Aktivitaet):
        target = aktivitaet
        activity_id = target.activity_id
        fallback_athlete_id = target.athlete_id
    elif isinstance(aktivitaet, int) and not isinstance(aktivitaet, bool):
        if aktivitaet < 1:
            raise ValueError("activity_id muss eine positive Zahl sein.")
        target = None
        activity_id = aktivitaet
        fallback_athlete_id = athlete_id
    else:
        raise TypeError("aktivitaet muss ein Aktivitaetsobjekt oder eine Aktivitaets-ID sein.")

    data = get_activity_details(activity_id, config_path=config_path, timeout=timeout)
    data = dict(data)
    data.setdefault("id", activity_id)
    detailed = _build_activity(data, fallback_athlete_id)

    # Bei Uebergabe einer ID ist das neu erzeugte Objekt bereits das Ergebnis.
    if target is None:
        return detailed

    if type(detailed) is not type(target):
        raise DataMappingError(
            f"Sportart der Aktivitaet {activity_id} hat sich zwischen Liste und Detailantwort geaendert."
        )

    # Das vorhandene Objekt aktualisieren; bereits geladene Messpunkte bleiben erhalten.
    for attribute in (
        "athlete_id",
        "name",
        "sport_type",
        "start_date",
        "timezone",
        "distance_m",
        "moving_time_s",
        "elapsed_time_s",
        "total_elevation_gain_m",
        "average_speed_m_s",
        "max_speed_m_s",
        "average_heartrate_bpm",
        "max_heartrate_bpm",
        "calories",
        "average_temp_c",
    ):
        setattr(target, attribute, getattr(detailed, attribute))

    if isinstance(target, LandAktivitaet):
        for attribute in (
            "elev_high_m",
            "elev_low_m",
            "average_cadence",
            "average_watts",
            "max_watts",
            "weighted_average_watts",
            "kilojoules",
            "device_watts",
        ):
            setattr(target, attribute, getattr(detailed, attribute))

    return target


def _extract_stream_arrays(streams: dict[str, Any] | list[Any]) -> dict[str, list[Any]]:
    """Normalisiert die moeglichen API-Antwortformen auf name -> Datenliste."""
    result: dict[str, list[Any]] = {}

    if isinstance(streams, dict):
        entries = streams.get("streams", streams)
        if not isinstance(entries, dict):
            raise DataMappingError("Stream-Antwort enthaelt kein Dictionary mit Streamtypen.")
        for name, content in entries.items():
            values = content.get("data", content.get("values")) if isinstance(content, dict) else content
            if isinstance(values, list):
                result[str(name)] = values
        return result

    if isinstance(streams, list):
        for entry in streams:
            if not isinstance(entry, dict):
                continue
            name = entry.get("type", entry.get("name"))
            values = entry.get("data", entry.get("values"))
            if name is not None and isinstance(values, list):
                result[str(name)] = values
        return result

    raise DataMappingError("Stream-Antwort hat ein unbekanntes Format.")


def _at(streams: dict[str, list[Any]], name: str, index: int) -> Any:
    values = streams.get(name)
    return values[index] if values is not None and index < len(values) else None


def _coordinates(streams, index):
    """Liest das optionale Koordinatenpaar eines Messpunkts."""
    raw_latlng = _at(streams, "latlng", index)
    latitude = longitude = None
    if isinstance(raw_latlng, (list, tuple)) and len(raw_latlng) >= 2:
        latitude = _optional_float(raw_latlng[0], f"latlng[{index}][0]")
        longitude = _optional_float(raw_latlng[1], f"latlng[{index}][1]")
    return {"latitude": latitude, "longitude": longitude}


def _build_measurement_points(
    aktivitaet: Aktivitaet,
    streams: dict[str, list[Any]],
) -> list[Messpunkt]:
    """Ordnet Streamwerte zeitlich zu und erstellt zur Sportart passende Messpunkte."""
    times = streams.get("time")
    if not times:
        if streams:
            raise DataMappingError(
                f"Aktivitaet {aktivitaet.activity_id}: Stream 'time' fehlt; "
                "Messpunkte koennen nicht zeitlich zugeordnet werden."
            )
        return []

    points: list[Messpunkt] = []
    previous_distance: float | None = None
    previous_elapsed: float | None = None

    for index, raw_elapsed in enumerate(times):
        elapsed_value = _optional_float(raw_elapsed, f"time[{index}]")
        if elapsed_value is None or elapsed_value < 0:
            raise DataMappingError(f"Aktivitaet {aktivitaet.activity_id}: time[{index}] ist ungueltig.")

        distance = _number(_at(streams, "distance", index), f"distance[{index}]")

        raw_velocity = _optional_float(
            _at(streams, "velocity_smooth", index),
            f"velocity_smooth[{index}]",
        )
        # speed_m_s ist die Geschwindigkeit aus zwei aufeinanderfolgenden
        # Distanz-/Zeitpunkten. velocity_smooth_m_s bleibt der eigene Strava-Stream.
        if previous_distance is not None and previous_elapsed is not None and elapsed_value > previous_elapsed:
            speed = max(0.0, (distance - previous_distance) / (elapsed_value - previous_elapsed))
        else:
            # Fuer den allerersten Punkt gibt es noch kein Intervall; dort
            # verwenden wir den geglaetteten Wert als bestmoegliche Naeherung.
            speed = raw_velocity if raw_velocity is not None else 0.0

        moving_value = _optional_bool(_at(streams, "moving", index), f"moving[{index}]")

        common = {
            "activity_id": aktivitaet.activity_id,
            "point_index": index,
            "time": aktivitaet.start_date + timedelta(seconds=elapsed_value),
            "elapsed_seconds": int(round(elapsed_value)),
            "distance_m": distance,
            "heartrate_bpm": _optional_int(_at(streams, "heartrate", index), f"heartrate[{index}]"),
            "speed_m_s": speed,
            "velocity_smooth_m_s": raw_velocity if raw_velocity is not None else speed,
            "moving": moving_value if moving_value is not None else speed > 0.0,
            **_coordinates(streams, index),
            "temperature_c": _optional_int(_at(streams, "temp", index), f"temp[{index}]"),
        }

        if isinstance(aktivitaet, SchwimmAktivitaet):
            point: Messpunkt = SchwimmMesspunkt(**common)
        elif isinstance(aktivitaet, RadAktivitaet):
            point = RadMesspunkt(
                **common,
                grade_percent=_optional_float(_at(streams, "grade_smooth", index), f"grade_smooth[{index}]"),
                altitude_m=_optional_float(_at(streams, "altitude", index), f"altitude[{index}]"),
                watts=_optional_int(_at(streams, "watts", index), f"watts[{index}]"),
                watts_calc=_optional_int(_at(streams, "watts_calc", index), f"watts_calc[{index}]"),
                cadence=_optional_int(_at(streams, "cadence", index), f"cadence[{index}]"),
            )
        elif isinstance(aktivitaet, LaufAktivitaet):
            point = LaufMesspunkt(
                **common,
                grade_percent=_optional_float(_at(streams, "grade_smooth", index), f"grade_smooth[{index}]"),
                altitude_m=_optional_float(_at(streams, "altitude", index), f"altitude[{index}]"),
                watts=_optional_int(_at(streams, "watts", index), f"watts[{index}]"),
                watts_calc=_optional_int(_at(streams, "watts_calc", index), f"watts_calc[{index}]"),
                cadence=_optional_int(_at(streams, "cadence", index), f"cadence[{index}]"),
            )
        elif isinstance(aktivitaet, LandAktivitaet):
            point = LandMesspunkt(
                **common,
                grade_percent=_optional_float(_at(streams, "grade_smooth", index), f"grade_smooth[{index}]"),
                altitude_m=_optional_float(_at(streams, "altitude", index), f"altitude[{index}]"),
                watts=_optional_int(_at(streams, "watts", index), f"watts[{index}]"),
                watts_calc=_optional_int(_at(streams, "watts_calc", index), f"watts_calc[{index}]"),
                cadence=_optional_int(_at(streams, "cadence", index), f"cadence[{index}]"),
            )
        else:
            point = Messpunkt(**common)

        points.append(point)
        previous_distance = distance
        previous_elapsed = elapsed_value

    return points


def lade_messpunkte(
    aktivitaet: Aktivitaet,
    config_path: str | Path | None = None,
    timeout: float = 120.0,
) -> list[Messpunkt]:
    """Laedt Streams fuer eine Aktivitaet, erstellt Messpunkte und speichert sie.

    Die Messpunkte werden in aktivitaet.messpunkte eingetragen und zusaetzlich
    als Liste zurueckgegeben. Bei fehlenden Streams ist die Liste leer.
    """
    raw_streams = get_activity_streams(
        aktivitaet.activity_id,
        config_path=config_path,
        timeout=timeout,
    )
    stream_arrays = _extract_stream_arrays(raw_streams)
    points = _build_measurement_points(aktivitaet, stream_arrays)
    aktivitaet.messpunkte = points
    return points


def lade_aktivitaet_mit_messpunkten(
    aktivitaet: Aktivitaet | int,
    *,
    details_aktualisieren: bool = True,
    athlete_id: int = DEFAULT_ATHLETE_ID,
    config_path: str | Path | None = None,
    timeout: float = 120.0,
) -> Aktivitaet:
    """Laedt eine ausgewaehlte Aktivitaet vollstaendig und gibt das Objekt zurueck.

    Wird eine Aktivitaets-ID uebergeben, werden zuerst die Details abgerufen,
    daraus die passende Datenmodell-Klasse erstellt und danach die Streams
    in Messpunkte umgewandelt. Wird ein vorhandenes Objekt uebergeben, wird
    dieses Objekt aktualisiert.
    """
    if isinstance(aktivitaet, int) and not isinstance(aktivitaet, bool):
        if not details_aktualisieren:
            raise ValueError(
                "Bei einer Aktivitaets-ID muessen Details geladen werden, damit Sportart und Startzeit bekannt sind."
            )
        result = lade_aktivitaetsdetails(
            aktivitaet,
            config_path=config_path,
            timeout=timeout,
            athlete_id=athlete_id,
        )
    elif isinstance(aktivitaet, Aktivitaet):
        result = aktivitaet
        if details_aktualisieren:
            lade_aktivitaetsdetails(result, config_path=config_path, timeout=timeout)
    else:
        raise TypeError("aktivitaet muss ein Aktivitaetsobjekt oder eine Aktivitaets-ID sein.")

    lade_messpunkte(result, config_path=config_path, timeout=timeout)
    return result


__all__ = [
    "DataMappingError",
    "lade_aktivitaeten",
    "lade_aktivitaetsdetails",
    "lade_messpunkte",
    "lade_aktivitaet_mit_messpunkten",
]
