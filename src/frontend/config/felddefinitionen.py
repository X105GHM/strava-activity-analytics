"""Felddefinitionen für die Anzeige von Aktivitäts- und Messpunktdaten."""

# =====================================================
#   Autor:                 Danilo
#   Erstellungsdatum:      27.11.2026
#   Zuletzt bearbeitet:    27.11.2026
#   Beschreibung:          Felddefinitionen für die Anzeige von Aktivitäts- und Messpunktdaten.
#   Datei:                 felddefinitionen.py
# =====================================================

from src.Backend.modelle.datenmodell import (
    Aktivitaet,
    LaufAktivitaet,
    LaufMesspunkt,
    Messpunkt,
    RadAktivitaet,
    RadMesspunkt,
    Zwischenzeit,
)

# Jeder Eintrag beschreibt den Wert genau so, wie ihn das Modell liefert.
FELDER: dict[str, tuple[str, str | None]] = {
    "activity_id": ("Aktivitäts-ID", None),
    "athlete_id": ("Athleten-ID", None),
    "name": ("Aktivitätsname", None),
    "sport_type": ("Sportart", None),
    "start_date": ("Startzeit", None),
    "timezone": ("Zeitzone", None),
    "point_index": ("Messpunktindex", None),
    "section_index": ("Abschnittsnummer", None),
    "time": ("Zeitpunkt", None),
    "elapsed_seconds": ("Verstrichene Zeit", "s"),
    "elapsed_time_s": ("Gesamtzeit", "s"),
    "moving_time_s": ("Bewegungszeit", "s"),
    "pause_time_s": ("Pausenzeit", "s"),
    "pause_percent": ("Pausenanteil", "%"),
    "distance_m": ("Distanz", "m"),
    "speed_m_s": ("Geschwindigkeit", "m/s"),
    "velocity_smooth_m_s": ("Geglättete Geschwindigkeit", "m/s"),
    "speed_km_h": ("Geschwindigkeit", "km/h"),
    "average_speed_m_s": ("Durchschnittsgeschwindigkeit", "m/s"),
    "average_speed_km_h": ("Durchschnittsgeschwindigkeit", "km/h"),
    "max_speed_m_s": ("Höchstgeschwindigkeit", "m/s"),
    "max_speed_km_h": ("Höchstgeschwindigkeit", "km/h"),
    "pace_min_km": ("Pace", "min/km"),
    "pace_min_100m": ("Pace", "min/100 m"),
    "average_pace_min_km": ("Durchschnittspace", "min/km"),
    "average_pace_min_100m": ("Durchschnittspace", "min/100 m"),
    "moving": ("In Bewegung", None),
    "latitude": ("Breitengrad", "°"),
    "longitude": ("Längengrad", "°"),
    "temperature_c": ("Temperatur", "°C"),
    "average_temp_c": ("Durchschnittstemperatur", "°C"),
    "grade_percent": ("Steigung", "%"),
    "altitude_m": ("Höhe", "m"),
    "elev_high_m": ("Höchster Punkt", "m"),
    "elev_low_m": ("Tiefster Punkt", "m"),
    "total_elevation_gain_m": ("Höhengewinn", "m"),
    "elevation_gain_m_per_km": ("Höhengewinn pro Kilometer", "m/km"),
    "heartrate_bpm": ("Herzfrequenz", "bpm"),
    "average_heartrate_bpm": ("Durchschnittliche Herzfrequenz", "bpm"),
    "max_heartrate_bpm": ("Maximale Herzfrequenz", "bpm"),
    "cadence": ("Kadenz", "1/min"),
    "average_cadence": ("Durchschnittliche Kadenz", "1/min"),
    "watts": ("Leistung", "W"),
    "watts_calc": ("Berechnete Leistung", "W"),
    "average_watts": ("Durchschnittsleistung", "W"),
    "max_watts": ("Maximale Leistung", "W"),
    "weighted_average_watts": ("Gewichtete Durchschnittsleistung", "W"),
    "device_watts": ("Leistung per Sensor gemessen", None),
    "kilojoules": ("Arbeit", "kJ"),
    "calories": ("Kalorienverbrauch", "kcal"),
    "messpunkte": ("Messpunkte", None),
    "kilometer_zwischenzeiten": ("Kilometerzwischenzeiten", None),
    "zwischenzeiten_100m": ("100-Meter-Zwischenzeiten", None),
}


def feldtitel(attribut: str, objekt: Aktivitaet | Messpunkt | Zwischenzeit | None = None) -> str:
    """Bildet den sportartspezifischen Feldtitel mit Einheit."""
    name, einheit = FELDER.get(attribut, (attribut, None))
    if attribut in ("cadence", "average_cadence"):
        if isinstance(objekt, (RadAktivitaet, RadMesspunkt)):
            name = "Trittfrequenz" if attribut == "cadence" else "Durchschnittliche Trittfrequenz"
            einheit = "U/min"
        elif isinstance(objekt, (LaufAktivitaet, LaufMesspunkt)):
            name = "Laufkadenz" if attribut == "cadence" else "Durchschnittliche Laufkadenz"
    return f"{name} [{einheit}]" if einheit else name
