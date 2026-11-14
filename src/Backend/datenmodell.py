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

@dataclass(kw_only=True)                # kw_only=True damit die Attribute nur als Schlüsselwortargumente übergeben werden können
class Messpunkt:                       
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
    grade_percent: float | None = None
    altitude_m: float | None
    watts: int | None
    watts_calc: int | None
    cadence: int | None = None


@dataclass(kw_only=True)
class RadMesspunkt(LandMesspunkt):
    @property
    def speed_km_h(self) -> float:
        return self.speed_m_s * 3.6


@dataclass(kw_only=True)
class LaufMesspunkt(LandMesspunkt):
    @property
    def pace_min_km(self) -> float | None:
        if not self.moving or self.speed_m_s <= 0:
            return None
        return 1000 / self.speed_m_s / 60


@dataclass(kw_only=True)
class SchwimmMesspunkt(Messpunkt):
    @property
    def pace_min_100m(self) -> float | None:
        if not self.moving or self.speed_m_s <= 0:
            return None
        return 100 / self.speed_m_s / 60


@dataclass(kw_only=True)
class Zwischenzeit:
    
    section_index: int
    distance_m: float
    elapsed_time_s: float

    @property
    def pace_min_km(self) -> float:
        return self.elapsed_time_s / 60 / (self.distance_m / 1000)

    @property
    def pace_min_100m(self) -> float:
        return self.elapsed_time_s / 60 / (self.distance_m / 100)


# ==========================================
# Aktivitäten
# ==========================================

@dataclass(kw_only=True)
class Aktivitaet:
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
        default_factory=list                    # Mit default_factory=list wird für jedes neu erzeugte Aktivitätsobjekt
    )                                           # eine separate Liste erstellt.

    @property
    def pause_time_s(self) -> int | None:
        if self.moving_time_s < 0 or self.elapsed_time_s < self.moving_time_s:
            return None
        return self.elapsed_time_s - self.moving_time_s

    @property
    def pause_percent(self) -> float | None:
        if self.elapsed_time_s <= 0 or self.pause_time_s is None:
            return None
        return self.pause_time_s / self.elapsed_time_s * 100


    # Zwischenzeiten von ChatGPT erstellt
    def _zwischenzeiten(self, section_distance_m: float) -> list[Zwischenzeit]:
        points = sorted(self.messpunkte, key=lambda point: point.point_index)
        boundaries: dict[int, float] = {}
        previous = None
        for point in points:
            if (not isfinite(point.distance_m)
                    or not isfinite(point.elapsed_seconds)
                    or point.distance_m < 0 or point.elapsed_seconds < 0):
                return []
            if previous is not None:
                distance = point.distance_m - previous.distance_m
                duration = point.elapsed_seconds - previous.elapsed_seconds
                if (distance < 0 or duration < 0
                        or point.point_index == previous.point_index
                        or (distance > 0 and duration == 0)):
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
            Zwischenzeit(section_index=index, distance_m=section_distance_m, elapsed_time_s=boundaries[index] - boundaries[index - 1])
            for index in sorted(boundaries)
            if index > 0 and index - 1 in boundaries
        ]


@dataclass(kw_only=True)
class LandAktivitaet(Aktivitaet):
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
        if self.distance_m <= 0 or self.total_elevation_gain_m < 0:
            return None
        return self.total_elevation_gain_m / (self.distance_m / 1000)


@dataclass(kw_only=True)
class RadAktivitaet(LandAktivitaet):
    @property
    def average_speed_km_h(self) -> float:
        return self.average_speed_m_s * 3.6

    @property
    def max_speed_km_h(self) -> float:
        return self.max_speed_m_s * 3.6


@dataclass(kw_only=True)
class LaufAktivitaet(LandAktivitaet):
    @property
    def kilometer_zwischenzeiten(self) -> list[Zwischenzeit]:
        return self._zwischenzeiten(1000)

    @property
    def average_pace_min_km(self) -> float | None:
        if self.distance_m <= 0 or self.moving_time_s <= 0:
            return None
        return self.moving_time_s / 60 / (self.distance_m / 1000)


@dataclass(kw_only=True)
class SchwimmAktivitaet(Aktivitaet):
    @property
    def zwischenzeiten_100m(self) -> list[Zwischenzeit]:
        return self._zwischenzeiten(100)

    @property
    def average_pace_min_100m(self) -> float | None:
        if self.distance_m <= 0 or self.moving_time_s <= 0:
            return None
        return self.moving_time_s / 60 / (self.distance_m / 100)
