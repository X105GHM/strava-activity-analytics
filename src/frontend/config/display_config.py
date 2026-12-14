"""Darstellung von Sportarten und Messwerten (Name, Icon, Farbe)."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Beschreibung:          Darstellung von Sportarten und Messwerten (Name, Icon, Farbe)
#   Datei:                 display_config.py
# =====================================================

from dataclasses import dataclass

from src.frontend.config.felddefinitionen import FELDER


@dataclass(frozen=True, kw_only=True)
class SportStyle:
    """Darstellung einer Sportart als beschriftetes Symbol."""

    name: str
    icon: str
    color: str


@dataclass(frozen=True, kw_only=True)
class MetricStyle:
    """Symbol und Farbe einer Messgröße."""

    emoji: str
    color: str


class DisplayConfig:
    """Gemeinsame Darstellungsregeln für Sportarten und Messgrößen."""

    SPORTS = {
        "Run": SportStyle(name="Laufen", icon="🏃", color="orange"),
        "Ride": SportStyle(name="Fahrradfahren", icon="🚴", color="green"),
        "Swim": SportStyle(name="Schwimmen", icon="🏊", color="blue"),
        "Hike": SportStyle(name="Wandern", icon="🥾", color="violet"),
        "Walk": SportStyle(name="Gehen", icon="🚶", color="gray"),
    }
    DEFAULT_SPORT = SportStyle(name="Sonstiges", icon="🏅", color="gray")

    METRICS = {
        "watts": MetricStyle(emoji="🟠", color="orange"),
        "heartrate_bpm": MetricStyle(emoji="🔴", color="red"),
        "cadence": MetricStyle(emoji="🟣", color="purple"),
        "speed_m_s": MetricStyle(emoji="🔵", color="dodgerblue"),
        "altitude_m": MetricStyle(emoji="⚪", color="gray"),
        "temperature_c": MetricStyle(emoji="🟢", color="green"),
    }
    DEFAULT_METRIC = MetricStyle(emoji="⚫", color="black")

    WEEKDAYS = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

    @staticmethod
    def sport(sport_type: str) -> SportStyle:
        """Liefert den Stil der Sportart oder den Standardstil."""
        return DisplayConfig.SPORTS.get(sport_type, DisplayConfig.DEFAULT_SPORT)

    @staticmethod
    def metric(column: str) -> MetricStyle:
        """Wählt Symbol und Farbe für eine Messwertspalte."""
        return DisplayConfig.METRICS.get(column, DisplayConfig.DEFAULT_METRIC)

    @staticmethod
    def name(column: str) -> str:
        """Liefert die deutsche Bezeichnung einer Messwertspalte."""
        return FELDER.get(column, (column, None))[0]  # erstes Element - deutscher Name

    @staticmethod
    def pill_label(column: str) -> str:
        """Kombiniert Symbol und Feldnamen für die Kanalauswahl."""
        return f"{DisplayConfig.metric(column).emoji}{DisplayConfig.name(column)}"
