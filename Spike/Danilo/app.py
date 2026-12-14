"""Prüft das Datenmodell anhand der lokalen CSV-Aktivitäten."""

# =====================================================
#   Autor:                 Danilo
#   Erstellungsdatum:      03.11.2026
#   Beschreibung:          Lädt und prüft echte Aktivitäten aus data/.
#   Datei:                 app.py
# =====================================================

import csv
import sys
from collections import Counter
from dataclasses import MISSING, fields
from datetime import datetime
from math import isclose, isfinite
from pathlib import Path
from types import NoneType
from typing import get_args, get_type_hints

projekt_ordner = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(projekt_ordner))

from src.Backend.modelle.datenmodell import (  # pylint: disable=wrong-import-position
    LaufAktivitaet,
    LaufMesspunkt,
    RadAktivitaet,
    RadMesspunkt,
    SchwimmAktivitaet,
    SchwimmMesspunkt,
)

SPORTKLASSEN = {
    "Ride": (RadAktivitaet, RadMesspunkt),
    "Run": (LaufAktivitaet, LaufMesspunkt),
    "Swim": (SchwimmAktivitaet, SchwimmMesspunkt),
}


def _konvertiere_feld(typ, text, feldname):
    if get_args(typ):
        typ = next(t for t in get_args(typ) if t is not NoneType)
    if typ is datetime:
        wert = datetime.fromisoformat(text.replace("Z", "+00:00"))
    elif typ is bool:
        if text.lower() not in {"true", "false"}:
            raise ValueError(f"Ungültiger Wahrheitswert: {feldname}={text}")
        wert = text.lower() == "true"
    else:
        wert = typ(text)
    if isinstance(wert, float) and not isfinite(wert):
        raise ValueError(f"Ungültiger Zahlenwert: {feldname}={text}")
    return wert


def aus_csv(klasse, zeile):
    """CSV-Werte anhand der Feldtypen des Datenmodells umwandeln."""
    zeile = dict(zeile)
    aliasnamen = {
        "activity_id": "id",
        "time": "timestamp",
        "average_heartrate_bpm": "average_heartrate",
        "max_heartrate_bpm": "max_heartrate",
        "speed_m_s": "velocity_m_s",
        "velocity_smooth_m_s": "velocity_m_s",
    }
    for ziel, quelle in aliasnamen.items():
        if ziel not in zeile and quelle in zeile:
            zeile[ziel] = zeile[quelle]
    if "id" in zeile:
        # Die Einzeldateien enthalten keine Athleten-ID oder Zeitzonenkennung.
        # 0 kennzeichnet hier eine unbekannte ID, keine tatsächliche Athleten-ID.
        zeile.setdefault("athlete_id", "0")
        zeile.setdefault("timezone", "unbekannt")
    typen = get_type_hints(klasse)
    werte = {}
    for feld in fields(klasse):
        if feld.name == "messpunkte":
            continue
        text = zeile.get(feld.name, "").strip()
        typ = typen[feld.name]
        if not text:
            if NoneType in get_args(typ):
                werte[feld.name] = None
            elif feld.default is MISSING and feld.default_factory is MISSING:
                raise ValueError(f"Pflichtfeld fehlt: {feld.name}")
            continue
        werte[feld.name] = _konvertiere_feld(typ, text, feld.name)
    return klasse(**werte)


def csv_zeilen(name):
    """Einzeldateien im Datenordner oder die bisherige Sammeldatei lesen."""
    datenordner = projekt_ordner / "data"
    ordner = datenordner / name
    dateien = sorted(ordner.glob("*.csv")) if ordner.is_dir() else [datenordner / f"{name}.csv"]
    if not dateien:
        raise ValueError(f"Keine CSV-Dateien in {ordner}")
    for pfad in dateien:
        with pfad.open(newline="", encoding="utf-8-sig") as datei:
            for nummer, zeile in enumerate(csv.DictReader(datei), start=2):
                yield pfad.relative_to(projekt_ordner), nummer, zeile


def lade_aktivitaeten():
    """Lädt die Grunddaten der Aktivitäten."""
    aktivitaeten = {}
    for pfad, nummer, zeile in csv_zeilen("activities"):
        try:
            sportart = zeile["sport_type"]
            if sportart not in SPORTKLASSEN:
                raise ValueError(f"Unbekannte Sportart: {sportart}")
            aktivitaet = aus_csv(SPORTKLASSEN[sportart][0], zeile)
            if aktivitaet.activity_id in aktivitaeten:
                raise ValueError(f"Doppelte Aktivitäts-ID: {aktivitaet.activity_id}")
            aktivitaeten[aktivitaet.activity_id] = aktivitaet
        except (ValueError, KeyError) as fehler:
            raise ValueError(f"{pfad}, Zeile {nummer}: {fehler}") from fehler

    for pfad, nummer, zeile in csv_zeilen("measurement_points"):
        try:
            aktivitaet = aktivitaeten[int(zeile["activity_id"])]
            punktklasse = SPORTKLASSEN[aktivitaet.sport_type][1]
            aktivitaet.messpunkte.append(aus_csv(punktklasse, zeile))
        except (ValueError, KeyError) as fehler:
            raise ValueError(f"{pfad}, Zeile {nummer}: {fehler}") from fehler
    return list(aktivitaeten.values())


def pruefe_wert(name, berechnet, erwartet):
    """Vergleicht einen berechneten Wert mit dem Referenzwert."""
    if erwartet is None:
        korrekt = berechnet is None
    else:
        korrekt = berechnet is not None and isclose(berechnet, erwartet, abs_tol=1e-9)
    if not korrekt:
        raise AssertionError(f"{name}: erwartet {erwartet}, erhalten {berechnet}")


def pruefe_aktivitaet(aktivitaet):
    """Kennzahlen aller Aktivitäten und Messpunkte gegen CSV-Basiswerte prüfen."""
    a = aktivitaet
    pause = a.elapsed_time_s - a.moving_time_s
    if a.moving_time_s < 0 or pause < 0:
        pause = None
    pruefe_wert("Pausenzeit", a.pause_time_s, pause)
    anteil = pause * 100 / a.elapsed_time_s if pause is not None and a.elapsed_time_s > 0 else None
    pruefe_wert("Pausenanteil", a.pause_percent, anteil)

    if isinstance(a, (RadAktivitaet, LaufAktivitaet)):
        anstieg = (
            a.total_elevation_gain_m * 1000 / a.distance_m
            if a.distance_m > 0 and a.total_elevation_gain_m >= 0
            else None
        )
        pruefe_wert("Höhenmeter pro Kilometer", a.elevation_gain_m_per_km, anstieg)
    if isinstance(a, RadAktivitaet):
        pruefe_wert("Durchschnitt km/h", a.average_speed_km_h, a.average_speed_m_s * 3600 / 1000)
        pruefe_wert("Maximum km/h", a.max_speed_km_h, a.max_speed_m_s * 3600 / 1000)
    else:
        strecke = 1000 if isinstance(a, LaufAktivitaet) else 100
        pace = a.moving_time_s * strecke / (60 * a.distance_m) if a.distance_m > 0 and a.moving_time_s > 0 else None
        pruefe_wert("Durchschnittspace", a.average_pace_min_km if strecke == 1000 else a.average_pace_min_100m, pace)

    for punkt in a.messpunkte:
        if isinstance(punkt, RadMesspunkt):
            pruefe_wert(f"Messpunkt {punkt.point_index}: km/h", punkt.speed_km_h, punkt.speed_m_s * 3600 / 1000)
        else:
            strecke = 1000 if isinstance(punkt, LaufMesspunkt) else 100
            pace = strecke / (60 * punkt.speed_m_s) if punkt.moving and punkt.speed_m_s > 0 else None
            pruefe_wert(
                f"Messpunkt {punkt.point_index}: Pace",
                punkt.pace_min_km if strecke == 1000 else punkt.pace_min_100m,
                pace,
            )

    abschnitte = (
        a.kilometer_zwischenzeiten
        if isinstance(a, LaufAktivitaet)
        else a.zwischenzeiten_100m if isinstance(a, SchwimmAktivitaet) else []
    )
    vorheriger_index = 0
    for abschnitt in abschnitte:
        if abschnitt.section_index <= vorheriger_index or abschnitt.elapsed_time_s <= 0:
            raise AssertionError("Ungültige Abschnittsnummer oder Abschnittszeit")
        vorheriger_index = abschnitt.section_index
        if abschnitt.section_index * abschnitt.distance_m > max(p.distance_m for p in a.messpunkte):
            raise AssertionError("Abschnitt überschreitet die aufgezeichnete Strecke")
        if abschnitt.elapsed_time_s > max(p.elapsed_seconds for p in a.messpunkte):
            raise AssertionError("Abschnitt überschreitet die aufgezeichnete Zeit")
    return abschnitte


def zahl(wert, einheit):
    """Formatiert den Wert zusammen mit seiner Einheit."""
    return "nicht bestimmbar" if wert is None else f"{wert:.2f} {einheit}"


def zeige_aktivitaet(a, abschnitte):
    """Gibt Kennzahlen und Zwischenzeiten einer Aktivität aus."""
    print(f"\n{a.name} | {a.sport_type} | ID {a.activity_id}")
    print(f"  Start: {a.start_date.isoformat()} | Strecke: {a.distance_m / 1000:.2f} km")
    print(f"  Messpunkte: {len(a.messpunkte)} | Bewegung: {a.moving_time_s} s | Gesamt: {a.elapsed_time_s} s")
    print(f"  Pause: {zahl(a.pause_time_s, 's')} ({zahl(a.pause_percent, '%')})")
    if isinstance(a, (RadAktivitaet, LaufAktivitaet)):
        print(f"  Anstieg: {zahl(a.elevation_gain_m_per_km, 'm/km')}")
    if isinstance(a, RadAktivitaet):
        print(f"  Geschwindigkeit: {zahl(a.average_speed_km_h, 'km/h')} | Maximum: {zahl(a.max_speed_km_h, 'km/h')}")
    elif isinstance(a, LaufAktivitaet):
        print(f"  Pace: {zahl(a.average_pace_min_km, 'min/km')}")
    else:
        print(f"  Pace: {zahl(a.average_pace_min_100m, 'min/100 m')}")
    punkt = next((p for p in a.messpunkte if p.moving and p.speed_m_s > 0), None)
    if punkt is not None:
        wert, einheit = (
            (punkt.speed_km_h, "km/h")
            if isinstance(punkt, RadMesspunkt)
            else (
                (punkt.pace_min_km, "min/km")
                if isinstance(punkt, LaufMesspunkt)
                else (punkt.pace_min_100m, "min/100 m")
            )
        )
        print(f"  Messpunkt {punkt.point_index}: {zahl(wert, einheit)}")
    if not isinstance(a, RadAktivitaet):
        print(f"  Vollständige Zwischenzeiten: {len(abschnitte)} (inklusive Pausen)")
        for abschnitt in abschnitte[:3]:
            pace, einheit = (
                (abschnitt.pace_min_km, "min/km")
                if isinstance(a, LaufAktivitaet)
                else (abschnitt.pace_min_100m, "min/100 m")
            )
            print(f"    Abschnitt {abschnitt.section_index}: {abschnitt.elapsed_time_s:.2f} s | {zahl(pace, einheit)}")
        if not abschnitte:
            print("    Keine auswertbaren vollständigen Abschnitte; Messpunktabdeckung prüfen.")
    print("  Kennzahlen geprüft: OK")


def main():
    """Lädt und überprüft die CSV-Beispielaktivitäten."""
    aktivitaeten = lade_aktivitaeten()
    if not aktivitaeten:
        raise ValueError("Keine Aktivitäten im data-Ordner vorhanden")
    print("Echte Aktivitäten aus data/activities/ und data/measurement_points/")
    print("Fehlende Metadaten: athlete_id=0, timezone=unbekannt; velocity_m_s wird als Geschwindigkeit übernommen.")
    print("Sportarten:", dict(Counter(a.sport_type for a in aktivitaeten)))
    for aktivitaet in aktivitaeten:
        try:
            abschnitte = pruefe_aktivitaet(aktivitaet)
        except AssertionError as fehler:
            raise AssertionError(f"Aktivität {aktivitaet.activity_id}: {fehler}") from fehler
        zeige_aktivitaet(aktivitaet, abschnitte)
    anzahl_punkte = sum(len(a.messpunkte) for a in aktivitaeten)
    print(f"\nErfolgreich geprüft: {len(aktivitaeten)} Aktivitäten und {anzahl_punkte} Messpunkte.")


if __name__ == "__main__":
    main()
