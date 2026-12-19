# =====================================================
#   Autor:                 Leo
#   Erstellungsdatum:      15.12.2026
#   Zuletzt bearbeitet:    19.12.2026
#   Beschreibung:          Berechnet Wochen- und Monatskilometer (#124)
#                          gesamt und getrennt nach Radfahren, Laufen
#                          und Schwimmen auf Basis eines uebergebenen
#                          Aktivitaeten-Datensatzes.
#   Datei:                 distanzauswertung.py
# =====================================================

"""
Berechnet die Trainingsdistanz (Wochen- und Monatskilometer) auf Basis
eines einmalig geladenen Aktivitaeten-Datensatzes.

KI-Hinweis: Dieser Code wurde mit Unterstuetzung von Gemini erstellt.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

from ..modelle.datenmodell import Aktivitaet
from .trainingsumfang_basis import (
    aktueller_stichtag,
    bestimme_sportart_key,
    filtere_zeitraum,
    monatsanfang_utc,
    wochenanfang_utc,
)


# =========================================================
# KONSTANTEN
# =========================================================

METER_PRO_KILOMETER: float = 1000.0
DISTANZ_NACHKOMMASTELLEN: int = 1


# =========================================================
# DATENMODELL (RUECKGABEWERT FUER STREAMLIT)
# =========================================================

@dataclass(frozen=True)
class DistanzAuswertung:
    """Ergebnis der Distanzberechnung in Kilometern (Issue #124)."""

    gesamt_km: float
    rad_km: float
    laufen_km: float
    schwimmen_km: float
    anzahl_aktivitaeten: int

    def als_dict(self) -> dict[str, float | int]:
        """Liefert die Werte als einfaches Dictionary fuer das Frontend."""
        return {
            "gesamt_km": self.gesamt_km,
            "rad_km": self.rad_km,
            "laufen_km": self.laufen_km,
            "schwimmen_km": self.schwimmen_km,
            "anzahl_aktivitaeten": self.anzahl_aktivitaeten,
        }


# =========================================================
# INTERNE HILFSFUNKTIONEN
# =========================================================

def _hole_distanz_m(aktivitaet: Aktivitaet) -> float:
    """Liest die Distanz in Metern sicher aus (fehlende Werte zaehlen als 0)."""
    wert = getattr(aktivitaet, "distance_m", 0.0)
    if wert is None or isinstance(wert, bool):
        return 0.0
    return max(0.0, float(wert))


def _berechne_distanzen_fuer_zeitraum(
    aktivitaeten: Iterable[Aktivitaet],
    start_datum: datetime,
    end_datum: datetime,
) -> DistanzAuswertung:
    """Gemeinsame Rechenlogik fuer Wochen- und Monatskilometer (DRY)."""
    im_zeitraum = filtere_zeitraum(aktivitaeten, start_datum, end_datum)

    summen_m: dict[str, float] = {"rad": 0.0, "laufen": 0.0, "schwimmen": 0.0}
    gesamt_m = 0.0

    for akt in im_zeitraum:
        distanz_m = _hole_distanz_m(akt)
        gesamt_m += distanz_m
        sportart = bestimme_sportart_key(akt)
        if sportart is not None:
            summen_m[sportart] += distanz_m

    return DistanzAuswertung(
        gesamt_km=round(gesamt_m / METER_PRO_KILOMETER, DISTANZ_NACHKOMMASTELLEN),
        rad_km=round(summen_m["rad"] / METER_PRO_KILOMETER, DISTANZ_NACHKOMMASTELLEN),
        laufen_km=round(summen_m["laufen"] / METER_PRO_KILOMETER, DISTANZ_NACHKOMMASTELLEN),
        schwimmen_km=round(
            summen_m["schwimmen"] / METER_PRO_KILOMETER, DISTANZ_NACHKOMMASTELLEN
        ),
        anzahl_aktivitaeten=len(im_zeitraum),
    )


# =========================================================
# OEFFENTLICHE HAUPTFUNKTIONEN
# =========================================================

def berechne_wochenkilometer(
    aktivitaeten: Iterable[Aktivitaet],
    *,
    stichtag: datetime | None = None,
) -> DistanzAuswertung:
    """Berechnet die Kilometer der aktuellen Kalenderwoche (ab Montag 00:00 Uhr)."""
    ende = aktueller_stichtag(stichtag)
    start = wochenanfang_utc(ende)
    return _berechne_distanzen_fuer_zeitraum(aktivitaeten, start, ende)


def berechne_monatskilometer(
    aktivitaeten: Iterable[Aktivitaet],
    *,
    stichtag: datetime | None = None,
) -> DistanzAuswertung:
    """Berechnet die Kilometer des aktuellen Kalendermonats (ab dem 1. des Monats)."""
    ende = aktueller_stichtag(stichtag)
    start = monatsanfang_utc(ende)
    return _berechne_distanzen_fuer_zeitraum(aktivitaeten, start, ende)


__all__ = [
    "DistanzAuswertung",
    "berechne_wochenkilometer",
    "berechne_monatskilometer",
]