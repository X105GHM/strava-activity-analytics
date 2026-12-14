"""Einheitenumrechnungen und Formatierungen für Zeit, Geschwindigkeit, Distanz und Leistung."""

# =====================================================
#   Autor:                 Danilo
#   Erstellungsdatum:      27.11.2026
#   Zuletzt bearbeitet:    27.11.2026
#   Beschreibung:          Einheitenumrechnungen und Formatierungen für Zeit, Geschwindigkeit, Distanz und Leistung.
#   Datei:                 einheiten.py
# =====================================================

from math import isfinite
from typing import Literal

Zeiteinheit = Literal["ms", "s", "min", "h"]
_SEKUNDEN_PRO_EINHEIT = {"ms": 0.001, "s": 1.0, "min": 60.0, "h": 3600.0}


def zeit_umrechnen(wert: float | None, von: Zeiteinheit, nach: Zeiteinheit) -> float | None:
    """Rechnet einen Zeitwert zwischen den angegebenen Einheiten um."""
    faktor = _SEKUNDEN_PRO_EINHEIT[von] / _SEKUNDEN_PRO_EINHEIT[nach]
    return None if wert is None else wert * faktor


def m_s_in_km_h(wert: float | None) -> float | None:
    """Rechnet m/s in km/h um."""
    return None if wert is None else wert * 3.6


def km_h_in_m_s(wert: float | None) -> float | None:
    """Rechnet km/h in m/s um."""
    return None if wert is None else wert / 3.6


def meter_in_kilometer(wert: float | None) -> float | None:
    """Rechnet meter in kilometer um."""
    return None if wert is None else wert / 1000


def kilometer_in_meter(wert: float | None) -> float | None:
    """Rechnet kilometer in meter um."""
    return None if wert is None else wert * 1000


def watt_in_kilowatt(wert: float | None) -> float | None:
    """Rechnet watt in kilowatt um."""
    return None if wert is None else wert / 1000


def kilowatt_in_watt(wert: float | None) -> float | None:
    """Rechnet kilowatt in watt um."""
    return None if wert is None else wert * 1000


def kilojoule_in_wh(wert: float | None) -> float | None:
    """Rechnet kilojoule in wh um."""
    return None if wert is None else wert / 3.6


def wh_in_kilojoule(wert: float | None) -> float | None:
    """Rechnet wh in kilojoule um."""
    return None if wert is None else wert * 3.6


def _anzeigesekunden(sekunden: float) -> int:
    ganze = int(sekunden)
    return ganze + (sekunden - ganze >= 0.5)


def formatiere_dauer(sekunden: float | None) -> str | None:
    """Formatiert Sekunden als Stunden, Minuten und Sekunden."""
    if sekunden is None or not isfinite(sekunden) or sekunden < 0:
        return None
    stunden, rest = divmod(_anzeigesekunden(sekunden), 3600)
    minuten, sekundenrest = divmod(rest, 60)
    return f"{stunden:02d}:{minuten:02d}:{sekundenrest:02d}"


def formatiere_pace(dezimalminuten: float | None) -> str | None:
    """Formatiert Dezimalminuten als Minuten und Sekunden pro Bezugsstrecke."""
    if dezimalminuten is None or dezimalminuten <= 0:
        return None
    sekunden = dezimalminuten * 60

    if not isfinite(sekunden):
        return None
    minuten, rest = divmod(_anzeigesekunden(sekunden), 60)
    return f"{minuten}:{rest:02d}"
