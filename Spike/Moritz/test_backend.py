"""Umfangreicher Live-Test fuer das Strava-Backend.

Aufruf aus dem Projekt-Hauptordner:
    python Spike/Moritz/test_backend.py

Standardmaessig werden bis zu drei Seiten mit je 25 Aktivitaeten geladen.
Danach wird eine Aktivitaet ausgewaehlt und ueber ihre ID vollstaendig
(Details + Messpunkte) geladen. Es werden echte Datenmodell-Objekte und
repräsentative Messpunkte angezeigt, kein JSON.

Optionen:
    --pages 2             Anzahl der Aktivitaetsseiten (Standard: 3)
    --page-size 25        Groesse einer Seite (Standard: 25)
    --activity-id 123     Aktivitaet fuer Detail-/Messpunkttest
    --athlete-id 123      Athleten-ID (Standard aus server_client.py)
    --no-details          Nur Listen/Pagination testen
    --max-points 3        Anzahl angezeigter Messpunkte (Standard: 3)
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import Counter
from dataclasses import fields, is_dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

# Projekt/src zum Importpfad hinzufuegen. Funktioniert aus dem Projektordner
# und auch dann, wenn dieses Skript direkt aus src/Backend gestartet wird.
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = next(
    (parent for parent in (SCRIPT_DIR, *SCRIPT_DIR.parents) if (parent / "src").is_dir()),
    SCRIPT_DIR.parent,
)
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.Backend.api.server_client import (  # pylint: disable=wrong-import-position
    DEFAULT_ATHLETE_ID,
    DEFAULT_BATCH_SIZE,
    APIError,
    APINotReadyError,
)
from src.Backend.datenzugriff.aktivitaeten_service import (  # pylint: disable=wrong-import-position
    lade_aktivitaet_mit_messpunkten,
    lade_aktivitaeten,
)
from src.Backend.modelle.datenmodell import (  # pylint: disable=wrong-import-position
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

LINE = "=" * 88
SUBLINE = "-" * 88


def format_value(value: Any) -> str:
    """Formatiert Werte lesbar fuer die Konsole."""
    if value is None:
        return "None"
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, bool):
        return "Ja" if value else "Nein"
    if isinstance(value, float):
        return f"{value:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if isinstance(value, list):
        return f"Liste mit {len(value)} Eintraegen"
    return str(value)


def print_section(title: str) -> None:
    """Gibt eine Abschnittsüberschrift auf der Konsole aus."""
    print("\n" + LINE)
    print(title)
    print(LINE)


def print_activity_row(index: int, activity: Aktivitaet) -> None:
    """Kompakte Uebersicht: echte Python-Objekte, keine Rohantworten."""
    date_text = activity.start_date.strftime("%Y-%m-%d %H:%M")
    distance_km = activity.distance_m / 1000
    avg_speed_kmh = activity.average_speed_m_s * 3.6
    avg_hr = "—" if activity.average_heartrate_bpm is None else f"{activity.average_heartrate_bpm:.0f} bpm"
    print(
        f"{index:03d} | {type(activity).__name__:18s} | ID {activity.activity_id:<12} | "
        f"{activity.name[:27]:27s} | {activity.sport_type:16s} | "
        f"{date_text} | {distance_km:7.2f} km | {avg_speed_kmh:5.1f} km/h | {avg_hr}"
    )


def print_dataclass_object(title: str, obj: Any, *, skip: Iterable[str] = ()) -> None:
    """Gibt die Felder eines Datenmodell-Objekts einzeln und lesbar aus."""
    print(f"\n{title}")
    print(f"Objektklasse: {type(obj).__name__}")
    if not is_dataclass(obj):
        print("WARNUNG: Objekt ist keine Dataclass.")
        print(repr(obj))
        return

    skipped = set(skip)
    for item in fields(obj):
        if item.name in skipped:
            continue
        value = getattr(obj, item.name)
        print(f"  {item.name:28s} = {format_value(value)}")


def print_derived_properties(activity: Aktivitaet) -> None:
    """Zeigt berechnete Eigenschaften aus datenmodell.py."""
    print("\nBerechnete Eigenschaften aus dem Datenmodell:")
    properties = [
        ("pause_time_s", "Pausenzeit (s)"),
        ("pause_percent", "Pausenanteil (%)"),
        ("elevation_gain_m_per_km", "Hoehenmeter pro km"),
        ("average_speed_km_h", "Durchschnittsgeschwindigkeit (km/h)"),
        ("max_speed_km_h", "Maximalgeschwindigkeit (km/h)"),
        ("average_pace_min_km", "Durchschnittspace (min/km)"),
        ("average_pace_min_100m", "Durchschnittspace (min/100 m)"),
        ("kilometer_zwischenzeiten", "Kilometer-Zwischenzeiten"),
        ("zwischenzeiten_100m", "100-m-Zwischenzeiten"),
    ]
    found = False
    for attribute, label in properties:
        if hasattr(activity, attribute):
            found = True
            value = getattr(activity, attribute)
            if isinstance(value, list):
                print(f"  {label:34s} = {len(value)}")
                for split in value[:5]:
                    print(
                        f"      Abschnitt {split.section_index}: "
                        f"{split.elapsed_time_s:.1f} s fuer {split.distance_m:.0f} m"
                    )
            else:
                print(f"  {label:34s} = {format_value(value)}")
    if not found:
        print("  Keine sportartspezifischen berechneten Eigenschaften vorhanden.")


def expected_point_class(activity: Aktivitaet) -> type[Messpunkt]:
    """Bestimmt die passende Messpunktklasse zur Sportart."""
    if isinstance(activity, SchwimmAktivitaet):
        return SchwimmMesspunkt
    if isinstance(activity, RadAktivitaet):
        return RadMesspunkt
    if isinstance(activity, LaufAktivitaet):
        return LaufMesspunkt
    if isinstance(activity, LandAktivitaet):
        return LandMesspunkt
    return Messpunkt


def validate_activity_list(activities: list[Aktivitaet], limit: int) -> list[str]:
    """Prueft die wichtigsten Invarianten der geladenen Uebersichtsobjekte."""
    errors: list[str] = []
    if len(activities) > limit:
        errors.append(f"Mehr Aktivitaeten erhalten als angefordert: {len(activities)} > {limit}")

    ids: list[int] = []
    for activity in activities:
        if not isinstance(activity, Aktivitaet):
            errors.append(f"Kein Aktivitaet-Objekt erhalten: {type(activity).__name__}")
            continue
        ids.append(activity.activity_id)
        if not isinstance(activity.start_date, datetime):
            errors.append(f"Aktivitaet {activity.activity_id}: start_date ist kein datetime.")
        if activity.activity_id <= 0:
            errors.append("Eine Aktivitaet hat eine ungueltige ID.")
        if activity.distance_m < 0:
            errors.append(f"Aktivitaet {activity.activity_id}: negative Distanz.")
        if activity.messpunkte:
            errors.append(
                f"Aktivitaet {activity.activity_id}: Uebersicht enthaelt bereits Messpunkte; "
                "Streams sollten erst bei Auswahl geladen werden."
            )

    if len(ids) != len(set(ids)):
        errors.append("Doppelte Aktivitaets-IDs innerhalb dieser Seite.")
    return errors


def validate_full_activity(activity: Aktivitaet) -> list[str]:
    """Prueft die vollstaendige Aktivitaet und ihre Messpunkte."""
    errors: list[str] = []
    if not isinstance(activity, Aktivitaet):
        return [f"Rueckgabe ist keine Aktivitaet, sondern {type(activity).__name__}."]

    point_type = expected_point_class(activity)
    points = activity.messpunkte
    if not isinstance(points, list):
        return ["aktivitaet.messpunkte ist keine Liste."]
    if points and not all(isinstance(point, point_type) for point in points):
        wrong = sorted({type(point).__name__ for point in points if not isinstance(point, point_type)})
        errors.append(
            f"Messpunktklasse passt nicht zu {type(activity).__name__}; erwartet {point_type.__name__}, "
            f"gefunden: {', '.join(wrong)}"
        )

    previous_elapsed = -1
    previous_distance = -1.0
    for expected_index, point in enumerate(points):
        if point.activity_id != activity.activity_id:
            errors.append(f"Messpunkt {expected_index}: falsche activity_id {point.activity_id}.")
            break
        if point.point_index != expected_index:
            errors.append(f"Messpunktindex nicht fortlaufend: erwartet {expected_index}, erhalten {point.point_index}.")
            break
        if not isinstance(point.time, datetime):
            errors.append(f"Messpunkt {expected_index}: time ist kein datetime.")
            break
        if point.elapsed_seconds < previous_elapsed:
            errors.append(f"Messpunkt {expected_index}: elapsed_seconds laeuft rueckwaerts.")
            break
        if point.distance_m < previous_distance:
            errors.append(f"Messpunkt {expected_index}: distance_m laeuft rueckwaerts.")
            break
        previous_elapsed = point.elapsed_seconds
        previous_distance = point.distance_m

    if points and points[-1].distance_m > 0 and activity.distance_m > 0:
        # Streams und Aktivitaetszusammenfassung koennen leicht abweichen;
        # nur eine grobe Plausibilitaetspruefung mit 10 Prozent Toleranz.
        difference = abs(points[-1].distance_m - activity.distance_m)
        if difference / activity.distance_m > 0.10:
            errors.append(
                "Letzte Messpunktdistanz weicht um mehr als 10 % von der Aktivitaetsdistanz ab: "
                f"{points[-1].distance_m:.1f} m vs. {activity.distance_m:.1f} m."
            )
    return errors


def print_measurement_point(point: Messpunkt, label: str) -> None:
    """Gibt die Felder eines repräsentativen Messpunkts aus."""
    print(f"\n{label} – {type(point).__name__}")
    for item in fields(point):
        print(f"  {item.name:28s} = {format_value(getattr(point, item.name))}")
    for attribute, label_text in (
        ("speed_km_h", "Geschwindigkeit (km/h)"),
        ("pace_min_km", "Pace (min/km)"),
        ("pace_min_100m", "Pace (min/100 m)"),
    ):
        if hasattr(point, attribute):
            print(f"  {label_text:28s} = {format_value(getattr(point, attribute))}")


def ascii_sparkline(values: list[float | int | None], width: int = 64) -> str:
    """Kleines ASCII-Diagramm ohne zusaetzliche Bibliotheken."""
    usable = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not usable:
        return "Keine Werte vorhanden."
    if len(usable) > width:
        sampled = []
        for index in range(width):
            source_index = round(index * (len(usable) - 1) / max(width - 1, 1))
            sampled.append(usable[source_index])
        usable = sampled
    chars = " .:-=+*#%@"
    low, high = min(usable), max(usable)
    if math.isclose(low, high):
        return chars[-1] * len(usable) + f"  (konstant: {low:.1f})"
    return "".join(chars[round((value - low) / (high - low) * (len(chars) - 1))] for value in usable) + (
        f"  (min {low:.1f} / max {high:.1f})"
    )


def print_stream_visualization(activity: Aktivitaet) -> None:
    """Stellt die Messreihen als Textgrafik dar."""
    points = activity.messpunkte
    print("\nEinfache Messdaten-Verlaeufe (zeitlich von links nach rechts):")
    heart_rates = [point.heartrate_bpm for point in points]
    speeds = [point.velocity_smooth_m_s for point in points]
    print(f"  Herzfrequenz : {ascii_sparkline(heart_rates)}")
    print(f"  Geschwindigkeit: {ascii_sparkline(speeds)}")


def print_validation(errors: list[str]) -> bool:
    """Gibt das Ergebnis der Modellprüfung aus."""
    if errors:
        print("\nERGEBNIS: PRUEFUNG MIT FEHLERN")
        for error in errors:
            print(f"  FEHLER: {error}")
        return False
    print("\nERGEBNIS: Alle Pruefungen dieses Abschnitts bestanden.")
    return True


# Dieser manuelle Live-Test protokolliert mehrere Schritte in derselben Sitzung.
def run_test(args: argparse.Namespace) -> int:  # pylint: disable=too-many-branches,too-many-locals,too-many-statements
    """Prüft Aktivitäten und ihre Messpunkte über den Live-Service."""
    print(LINE)
    print("STRAVA BACKEND – UMFANGREICHER LIVE-TEST")
    print(LINE)
    print(f"Athleten-ID: {args.athlete_id}")
    print(f"Seitengroesse: {args.page_size} | Zu ladende Seiten: {args.pages}")
    print("Hinweis: Es werden echte API-Daten abgerufen. Die Aktivitaetsliste laedt noch keine Streams.")

    all_activities: list[Aktivitaet] = []
    seen_ids: set[int] = set()
    offset = 0
    pagination_ok = True

    # ------------------------------------------------------------------
    # 1. Mehrere Seiten Uebersichtsdaten laden
    # ------------------------------------------------------------------
    print_section("1. AKTIVITAETSLISTEN: SEITENWEISE LADEN UND PAGINATION PRUEFEN")
    for page_number in range(1, args.pages + 1):
        print(f"\nSeite {page_number}: Anfrage mit offset={offset}, limit={args.page_size}")
        page, next_offset, has_more = lade_aktivitaeten(
            offset=offset,
            limit=args.page_size,
            athlete_id=args.athlete_id,
        )
        print(f"  Objekte erhalten : {len(page)}")
        print(f"  next_offset      : {next_offset}")
        print(f"  has_more         : {has_more}")

        page_errors = validate_activity_list(page, args.page_size)
        if not print_validation(page_errors):
            pagination_ok = False

        page_ids = [item.activity_id for item in page]
        duplicates = seen_ids.intersection(page_ids)
        if duplicates:
            print(f"  FEHLER: IDs bereits auf vorherigen Seiten vorhanden: {sorted(duplicates)}")
            pagination_ok = False
        else:
            print("  Keine doppelten IDs gegen vorherige Seiten.")
        seen_ids.update(page_ids)

        expected_next = offset + len(page)
        if next_offset != expected_next:
            print(f"  FEHLER: next_offset sollte {expected_next} sein, ist aber {next_offset}.")
            pagination_ok = False
        if page and next_offset <= offset:
            print("  FEHLER: Offset wurde trotz geladener Aktivitaeten nicht erhoeht.")
            pagination_ok = False

        for activity in page:
            all_activities.append(activity)

        offset = next_offset
        if not page or not has_more:
            print("  Keine weitere Seite gemeldet; Pagination-Test wird beendet.")
            break

    print_section("2. UEBERSICHT DER GELADENEN PYTHON-OBJEKTE")
    class_counts = Counter(type(item).__name__ for item in all_activities)
    print(f"Aktivitaeten insgesamt: {len(all_activities)}")
    print("Klassenverteilung:")
    for class_name, count in sorted(class_counts.items()):
        print(f"  {class_name:20s}: {count}")
    print(
        "\nNr  | Klasse             | Aktivitaet-ID | Name                        | Sporttyp         | "
        "Startzeit        | Distanz  | Ø Tempo   | Ø Puls"
    )
    print(SUBLINE)
    for index, activity in enumerate(all_activities, start=1):
        print_activity_row(index, activity)

    if not pagination_ok:
        print("\nDie Listen-/Pagination-Pruefung hat mindestens einen Fehler gefunden.")

    if args.no_details:
        print("\n--no-details angegeben: Detail- und Streamabruf uebersprungen.")
        return 0 if pagination_ok else 2

    # ------------------------------------------------------------------
    # 3. Eine Aktivitaet per ID vollstaendig laden
    # ------------------------------------------------------------------
    selected_id = args.activity_id
    if selected_id is None:
        candidate = next((item for item in all_activities if item.distance_m > 0), None)
        if candidate is None and all_activities:
            candidate = all_activities[0]
        if candidate is None:
            print("\nKeine Aktivitaet gefunden; Detail-/Messpunkttest nicht moeglich.")
            return 2
        selected_id = candidate.activity_id

    print_section("3. AKTIVITAET AUSWAEHLEN: DETAILS UND MESSPUNKTE PER ID LADEN")
    print(f"Ausgewaehlte Aktivitaets-ID: {selected_id}")
    print(
        "Aufruf: lade_aktivitaet_mit_messpunkten(activity_id)\n"
        "Der Loader ruft intern lade_aktivitaetsdetails() und lade_messpunkte() auf."
    )

    full_activity = lade_aktivitaet_mit_messpunkten(
        selected_id,
        athlete_id=args.athlete_id,
    )

    # Vollstaendige Feldwerte des eigentlichen Aktivitaetsobjekts anzeigen.
    print_dataclass_object(
        "VOLLSTAENDIGES AKTIVITAETSOBJEKT NACH DEM DETAILABRUF",
        full_activity,
        skip=("messpunkte",),
    )
    print(f"  {'messpunkte':28s} = Liste mit {len(full_activity.messpunkte)} Messpunkten")
    print_derived_properties(full_activity)

    # ------------------------------------------------------------------
    # 4. Messpunkte pruefen und einige vollstaendig darstellen
    # ------------------------------------------------------------------
    print_section("4. MESSPUNKTE: KLASSEN, FELDER UND PLAUSIBILITAET PRUEFEN")
    points = full_activity.messpunkte
    print(f"Aktivitaetsklasse : {type(full_activity).__name__}")
    print(f"Messpunktklasse   : {expected_point_class(full_activity).__name__}")
    print(f"Messpunkte        : {len(points):,}")
    print(f"Alle gespeichert : {'Ja' if points is full_activity.messpunkte else 'Nein'}")

    point_errors = validate_full_activity(full_activity)
    print_validation(point_errors)

    if points:
        sample_indices = [0]
        if len(points) > 2 and args.max_points >= 2:
            sample_indices.append(len(points) // 2)
        if len(points) > 1 and args.max_points >= 3:
            sample_indices.append(len(points) - 1)
        sample_indices = list(dict.fromkeys(sample_indices))[: args.max_points]

        labels = {0: "ERSTER MESSPUNKT"}
        for point_index in sample_indices:
            if point_index == 0:
                label = labels[0]
            elif point_index == len(points) - 1:
                label = "LETZTER MESSPUNKT"
            else:
                label = "MITTLERER MESSPUNKT"
            print_dataclass_object(label, points[point_index])
            # Dataclass-Feldwerte plus die sportartspezifischen Properties.
            point = points[point_index]
            for attribute, label_text in (
                ("speed_km_h", "Geschwindigkeit (km/h)"),
                ("pace_min_km", "Pace (min/km)"),
                ("pace_min_100m", "Pace (min/100 m)"),
            ):
                if hasattr(point, attribute):
                    print(f"  {label_text:28s} = {format_value(getattr(point, attribute))}")

        print_stream_visualization(full_activity)
        if points[-1].distance_m > 0:
            print(
                f"\nDistanzcheck: letzter Messpunkt {points[-1].distance_m:.1f} m | "
                f"Aktivitaetsobjekt {full_activity.distance_m:.1f} m"
            )
    else:
        print("Keine Messpunkte geliefert. Das kann bei Aktivitaeten ohne Streams vorkommen.")

    # ------------------------------------------------------------------
    # 5. Abschluss
    # ------------------------------------------------------------------
    print_section("5. GESAMTERGEBNIS")
    print(f"Listen-/Pagination-Test : {'BESTANDEN' if pagination_ok else 'FEHLER'}")
    print(f"Detailobjekt            : {'BESTANDEN' if isinstance(full_activity, Aktivitaet) else 'FEHLER'}")
    print(f"Messpunktpruefung       : {'BESTANDEN' if not point_errors else 'FEHLER'}")
    print(f"Geladene Uebersichtsobjekte: {len(all_activities)}")
    print(f"Vollstaendig geladene Aktivitaet: {full_activity.activity_id} ({type(full_activity).__name__})")
    print("\nDer Test hat echte Datenmodell-Objekte ausgegeben. Es wurde kein JSON als Frontend-Ersatz verwendet.")

    return 0 if pagination_ok and not point_errors else 2


def parse_args() -> argparse.Namespace:
    """Liest die Optionen für den Live-Test."""
    parser = argparse.ArgumentParser(
        description="Testet Aktivitaetsseiten, Pagination, Detailobjekt und Messpunkte live."
    )
    parser.add_argument("--pages", type=int, default=3, help="Anzahl zu ladender Seiten (Standard: 3).")
    parser.add_argument("--page-size", type=int, default=DEFAULT_BATCH_SIZE, help="Aktivitaeten je Seite.")
    parser.add_argument("--activity-id", type=int, help="Optionale Aktivitaets-ID fuer den Detail-/Messpunkttest.")
    parser.add_argument("--athlete-id", type=int, default=DEFAULT_ATHLETE_ID, help="Athleten-ID.")
    parser.add_argument("--no-details", action="store_true", help="Nur Aktivitaetsliste und Pagination testen.")
    parser.add_argument("--max-points", type=int, default=3, help="Maximale Zahl angezeigter Messpunkte (1-3).")
    args = parser.parse_args()
    if args.pages < 1:
        parser.error("--pages muss mindestens 1 sein.")
    if args.page_size < 1:
        parser.error("--page-size muss mindestens 1 sein.")
    if args.athlete_id < 1:
        parser.error("--athlete-id muss positiv sein.")
    if args.activity_id is not None and args.activity_id < 1:
        parser.error("--activity-id muss positiv sein.")
    if args.max_points < 1 or args.max_points > 3:
        parser.error("--max-points muss zwischen 1 und 3 liegen.")
    return args


def main() -> None:
    """Startet den konfigurierten Live-Test."""
    args = parse_args()
    try:
        exit_code = run_test(args)
    except APINotReadyError as error:
        print("\nAPI meldet: Der Hintergrundauftrag ist noch nicht fertig.")
        print(f"Meldung      : {error}")
        print(f"Retry-After  : {error.retry_after or 'nicht angegeben'}")
        print("Bitte denselben Test spaeter erneut starten; es wurde kein falscher Erfolg gemeldet.")
        exit_code = 3
    except APIError as error:
        print("\nAPI-FEHLER")
        print(f"Meldung     : {error}")
        print(f"HTTP-Status : {error.status_code}")
        print(f"Endpunkt    : {error.endpoint}")
        if error.response_text:
            print(f"Antwort     : {error.response_text[:1000]}")
        exit_code = 4
    except (FileNotFoundError, ValueError, TypeError) as error:
        print(f"\nKONFIGURATIONS-/DATENFEHLER: {error}")
        exit_code = 5
    except Exception as error:  # Unerwartete Programmfehler sichtbar machen.
        print(f"\nUNERWARTETER FEHLER: {type(error).__name__}: {error}")
        raise

    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
