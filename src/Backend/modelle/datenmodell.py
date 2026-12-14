"""Datenmodell fuer Strava-Aktivitaeten mit Vererbung und Messpunkten."""

# =====================================================
#   Autor:                 Danilo
#   Erstellungsdatum:      03.11.2026
#   Zuletzt bearbeitet:    06.11.2026
#   Beschreibung:          Datenmodell fuer Strava-Aktivitaeten mit Vererbung und Messpunkten.
#   Datei:                 datenmodell.py
# =====================================================

# Die Einschätzung ob ein member optional ist oder nicht, basiert auf einer Analyse der Testdaten von ChatGPT.
# Sensordaten können je nach Sportart, Aufnahmegeraet und Import fehlen.

from dataclasses import dataclass, field
from datetime import datetime
from math import isfinite

# ==========================================
# Messpunkte
# ==========================================


@dataclass(kw_only=True)  # kw_only=True damit die Attribute nur als Schlüsselwortargumente übergeben werden können
# Die Felder bilden das gemeinsame Strava-Datenschema ab.
class Messpunkt:  # pylint: disable=too-many-instance-attributes
    """Ein Zeitpunkt im Aktivitätsstream mit Sensor- und Bewegungsdaten."""

    activity_id: int
    point_index: int
    time: datetime
    elapsed_seconds: int
    distance_m: float
    heartrate_bpm: int | None
    speed_m_s: float
    velocity_smooth_m_s: float
    moving: bool
    latitude: float | None = None
    longitude: float | None = None
    temperature_c: int | None = None


@dataclass(kw_only=True)
class LandMesspunkt(Messpunkt):
    """Messpunkt mit Höhe, Steigung und optionalen Leistungsdaten."""

    grade_percent: float | None = None
    altitude_m: float | None
    watts: int | None
    watts_calc: int | None
    cadence: int | None = None


@dataclass(kw_only=True)
class RadMesspunkt(LandMesspunkt):
    """Messpunkt einer Radfahrt mit Geschwindigkeit in km/h."""

    @property
    def speed_km_h(self) -> float:
        """Geschwindigkeit des Messpunkts in Kilometern pro Stunde."""
        return self.speed_m_s * 3.6


@dataclass(kw_only=True)
class LaufMesspunkt(LandMesspunkt):
    """Messpunkt eines Laufs mit Kilometerpace."""

    @property
    def pace_min_km(self) -> float | None:
        """Zeit pro Kilometer in Dezimalminuten."""
        if not self.moving or self.speed_m_s <= 0:
            return None
        return 1000 / self.speed_m_s / 60


@dataclass(kw_only=True)
class SchwimmMesspunkt(Messpunkt):
    """Messpunkt einer Schwimmaktivität mit Pace pro 100 Meter."""

    @property
    def pace_min_100m(self) -> float | None:
        """Zeit pro 100 Meter in Dezimalminuten."""
        if not self.moving or self.speed_m_s <= 0:
            return None
        return 100 / self.speed_m_s / 60


@dataclass(kw_only=True)
class Zwischenzeit:
    """Dauer und Distanz eines abgeschlossenen Abschnitts."""

    section_index: int
    distance_m: float
    elapsed_time_s: float

    @property
    def pace_min_km(self) -> float:
        """Zeit pro Kilometer in Dezimalminuten."""
        return self.elapsed_time_s / 60 / (self.distance_m / 1000)

    @property
    def pace_min_100m(self) -> float:
        """Zeit pro 100 Meter in Dezimalminuten."""
        return self.elapsed_time_s / 60 / (self.distance_m / 100)


# ==========================================
# Aktivitäten
# ==========================================


@dataclass(kw_only=True)
# Die Felder bilden das gemeinsame Strava-Datenschema ab.
class Aktivitaet:  # pylint: disable=too-many-instance-attributes
    """Grunddaten einer Aktivität und ihre zugehörigen Messpunkte."""

    activity_id: int
    athlete_id: int
    name: str
    sport_type: str
    start_date: datetime
    timezone: str

    distance_m: float
    moving_time_s: int
    elapsed_time_s: int
    total_elevation_gain_m: float

    average_speed_m_s: float
    max_speed_m_s: float
    average_heartrate_bpm: float | None
    max_heartrate_bpm: float | None
    calories: float | None
    average_temp_c: float | None = None

    messpunkte: list[Messpunkt] = field(
        default_factory=list  # Mit default_factory=list wird für jedes neu erzeugte Aktivitätsobjekt
    )  # eine separate Liste erstellt.

    @property
    def pause_time_s(self) -> int | None:
        """Differenz zwischen Gesamtzeit und Bewegungszeit in Sekunden."""
        if self.moving_time_s < 0 or self.elapsed_time_s < self.moving_time_s:
            return None
        return self.elapsed_time_s - self.moving_time_s

    @property
    def pause_percent(self) -> float | None:
        """Anteil der Pausen an der Gesamtzeit in Prozent."""
        if self.elapsed_time_s <= 0 or self.pause_time_s is None:
            return None
        return self.pause_time_s / self.elapsed_time_s * 100

    # Zwischenzeiten von ChatGPT erstellt
    def _zwischenzeiten(self, section_distance_m: float) -> list[Zwischenzeit]:
        points = sorted(self.messpunkte, key=lambda point: point.point_index)
        boundaries: dict[int, float] = {}
        previous = None
        for point in points:
            if (
                not isfinite(point.distance_m)
                or not isfinite(point.elapsed_seconds)
                or point.distance_m < 0
                or point.elapsed_seconds < 0
            ):
                return []
            if previous is not None:
                distance = point.distance_m - previous.distance_m
                duration = point.elapsed_seconds - previous.elapsed_seconds
                if (
                    distance < 0
                    or duration < 0
                    or point.point_index == previous.point_index
                    or (distance > 0 and duration == 0)
                ):
                    return []
                if 0 < distance <= section_distance_m:
                    first = int(previous.distance_m // section_distance_m) + 1
                    last = int(point.distance_m // section_distance_m)
                    for index in range(first, last + 1):
                        fraction = (index * section_distance_m - previous.distance_m) / distance
                        boundaries[index] = previous.elapsed_seconds + fraction * duration
            # Bei Stillstand an einer Grenze gilt die erste Ankunftszeit.
            if point.distance_m % section_distance_m == 0:
                index = int(point.distance_m // section_distance_m)
                boundaries.setdefault(index, point.elapsed_seconds)
            previous = point
        return [
            Zwischenzeit(
                section_index=index,
                distance_m=section_distance_m,
                elapsed_time_s=boundaries[index] - boundaries[index - 1],
            )
            for index in sorted(boundaries)
            if index > 0 and index - 1 in boundaries
        ]


@dataclass(kw_only=True)
# Die Felder bilden das gemeinsame Strava-Datenschema ab.
class LandAktivitaet(Aktivitaet):  # pylint: disable=too-many-instance-attributes
    """Aktivität an Land mit Höhen- und Leistungsdaten."""

    elev_high_m: float | None
    elev_low_m: float | None

    average_cadence: float | None = None
    average_watts: float | None = None
    max_watts: float | None = None
    weighted_average_watts: float | None = None
    kilojoules: float | None = None
    device_watts: bool | None = None

    @property
    def elevation_gain_m_per_km(self) -> float | None:
        """Höhengewinn in Metern pro gefahrenem oder gelaufenem Kilometer."""
        if self.distance_m <= 0 or self.total_elevation_gain_m < 0:
            return None
        return self.total_elevation_gain_m / (self.distance_m / 1000)


@dataclass(kw_only=True)
class RadAktivitaet(LandAktivitaet):
    """Radfahrt mit abgeleiteten Geschwindigkeiten."""

    @property
    def average_speed_km_h(self) -> float:
        """Durchschnittsgeschwindigkeit in Kilometern pro Stunde."""
        return self.average_speed_m_s * 3.6

    @property
    def max_speed_km_h(self) -> float:
        """Höchstgeschwindigkeit in Kilometern pro Stunde."""
        return self.max_speed_m_s * 3.6


@dataclass(kw_only=True)
class LaufAktivitaet(LandAktivitaet):
    """Lauf mit Kilometerpace und Zwischenzeiten."""

    @property
    def kilometer_zwischenzeiten(self) -> list[Zwischenzeit]:
        """Zwischenzeiten für vollständige Kilometerabschnitte."""
        return self._zwischenzeiten(1000)

    @property
    def average_pace_min_km(self) -> float | None:
        """Mittlere Bewegungszeit pro Kilometer in Minuten."""
        if self.distance_m <= 0 or self.moving_time_s <= 0:
            return None
        return self.moving_time_s / 60 / (self.distance_m / 1000)


@dataclass(kw_only=True)
class SchwimmAktivitaet(Aktivitaet):
    """Schwimmaktivität mit Auswertung pro 100 Meter."""

    @property
    def zwischenzeiten_100m(self) -> list[Zwischenzeit]:
        """Zwischenzeiten für vollständige 100-Meter-Abschnitte."""
        return self._zwischenzeiten(100)

    @property
    def average_pace_min_100m(self) -> float | None:
        """Mittlere Bewegungszeit pro 100 Meter in Minuten."""
        if self.distance_m <= 0 or self.moving_time_s <= 0:
            return None
        return self.moving_time_s / 60 / (self.distance_m / 100)
