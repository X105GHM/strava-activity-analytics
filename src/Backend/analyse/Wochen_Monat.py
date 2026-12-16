# =====================================================
#   Autor:                 Leo
#   Erstellungsdatum:      15.12.2026
#   Zuletzt bearbeitet:    15.12.2026
#   Beschreibung:          Berechnet Wochen- und Monatskilometer (#124) sowie
#                          die woechentliche Trainingszeit (#122) gesamt und
#                          getrennt nach Radfahren, Laufen und Schwimmen.
#   Datei:                 trainingsumfang.py
# =====================================================

"""
Berechnet den Trainingsumfang (Distanz und Zeit) fuer die aktuelle
Kalenderwoche sowie den aktuellen Kalendermonat auf Basis der zentralen
Daten-Schnittstelle.

KI-Hinweis: Dieser Code wurde mit Unterstuetzung von Gemini erstellt.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, Protocol

from ..modelle.datenmodell import (
    Aktivitaet,
    LaufAktivitaet,
    RadAktivitaet,
    SchwimmAktivitaet,
)
from ..schnittstelle.interface import daten


# =========================================================
# KONSTANTEN
# =========================================================

METER_PRO_KILOMETER: float = 1000.0
DISTANZ_NACHKOMMASTELLEN: int = 1


# =========================================================
# SCHNITTSTELLE FUER DATENQUELLE (DEPENDENCY INVERSION)
# =========================================================

class AktivitaetenDatenQuelle(Protocol):
    """Minimale Schnittstelle zum Laden der Aktivitaetenliste (erleichtert Tests)."""

    def aktivitaeten(
        self,
        offset: int = 0,
    ) -> tuple[list[Aktivitaet], int, bool]: ...


# =========================================================
# DATENMODELLE (RUECKGABEWERTE FUER STREAMLIT)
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


@dataclass(frozen=True)
class TrainingszeitAuswertung:
    """Ergebnis der Trainingszeit in Sekunden und formatiert (Issue #122)."""

    gesamt_sekunden: int
    rad_sekunden: int
    laufen_sekunden: int
    schwimmen_sekunden: int
    anzahl_aktivitaeten: int

    @property
    def gesamt_formatiert(self) -> str:
        return formatiere_trainingszeit(self.gesamt_sekunden)

    @property
    def rad_formatiert(self) -> str:
        return formatiere_trainingszeit(self.rad_sekunden)

    @property
    def laufen_formatiert(self) -> str:
        return formatiere_trainingszeit(self.laufen_sekunden)

    @property
    def schwimmen_formatiert(self) -> str:
        return formatiere_trainingszeit(self.schwimmen_sekunden)

    def als_dict(self) -> dict[str, int | str]:
        """Liefert Sekunden und formatierte Texte als Dictionary fuer das Frontend."""
        return {
            "gesamt_sekunden": self.gesamt_sekunden,
            "gesamt_formatiert": self.gesamt_formatiert,
            "rad_sekunden": self.rad_sekunden,
            "rad_formatiert": self.rad_formatiert,
            "laufen_sekunden": self.laufen_sekunden,
            "laufen_formatiert": self.laufen_formatiert,
            "schwimmen_sekunden": self.schwimmen_sekunden,
            "schwimmen_formatiert": self.schwimmen_formatiert,
            "anzahl_aktivitaeten": self.anzahl_aktivitaeten,
        }


# =========================================================
# HILFSFUNKTIONEN (SINGLE RESPONSIBILITY & DRY)
# =========================================================

def _mit_utc(datum: datetime) -> datetime:
    """Stellt sicher, dass ein Datum fuer Vergleiche immer eine Zeitzone hat."""
    return datum.replace(tzinfo=timezone.utc) if datum.tzinfo is None else datum


def _aktueller_stichtag(stichtag: datetime | None) -> datetime:
    """Liefert den uebergebenen Stichtag oder die aktuelle UTC-Zeit."""
    return _mit_utc(stichtag) if stichtag is not None else datetime.now(timezone.utc)


def _wochenanfang_utc(stichtag: datetime) -> datetime:
    """Berechnet Montag 00:00:00 Uhr der Kalenderwoche des Stichtags."""
    basis = _mit_utc(stichtag)
    montag = basis - timedelta(days=basis.weekday())
    return montag.replace(hour=0, minute=0, second=0, microsecond=0)


def _monatsanfang_utc(stichtag: datetime) -> datetime:
    """Berechnet den 1. Tag 00:00:00 Uhr des Kalendermonats des Stichtags."""
    basis = _mit_utc(stichtag)
    return basis.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def formatiere_trainingszeit(sekunden: float | int) -> str:
    """Formatiert Sekunden als 'Xh Ym' (z. B. '8h 15m', bei 0 -> '0h 0m')."""
    sichere_sekunden = max(0, int(round(sekunden)))
    gesamt_minuten = sichere_sekunden // 60
    stunden, minuten = divmod(gesamt_minuten, 60)
    return f"{stunden}h {minuten}m"


def _lade_alle_aktivitaeten(
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> list[Aktivitaet]:
    """Laedt alle verfuegbaren Aktivitaeten ueber die Seiten-Logik des Interfaces."""
    alle_aktivitaeten: list[Aktivitaet] = []
    offset = 0
    has_more = True

    while has_more:
        seite, next_offset, has_more = datenquelle.aktivitaeten(offset=offset)
        alle_aktivitaeten.extend(seite)
        if not seite or next_offset == offset:
            break
        offset = next_offset

    return alle_aktivitaeten


def _filtere_zeitraum(
    aktivitaeten: Iterable[Aktivitaet],
    start_datum: datetime,
    end_datum: datetime,
) -> list[Aktivitaet]:
    """Filtert alle Aktivitaeten, deren Startdatum im Zeitraum [start, ende] liegt."""
    start_utc = _mit_utc(start_datum)
    ende_utc = _mit_utc(end_datum)
    gefiltert: list[Aktivitaet] = []

    for akt in aktivitaeten:
        start = getattr(akt, "start_date", None)
        if start is None:
            continue
        akt_datum = _mit_utc(start)
        if start_utc <= akt_datum <= ende_utc:
            gefiltert.append(akt)

    return gefiltert


def _bestimme_sportart_key(aktivitaet: Aktivitaet) -> str | None:
    """Ordnet eine Aktivitaet den drei Zielsportarten zu (oder None fuer sonstige)."""
    if isinstance(aktivitaet, RadAktivitaet):
        return "rad"
    if isinstance(aktivitaet, LaufAktivitaet):
        return "laufen"
    if isinstance(aktivitaet, SchwimmAktivitaet):
        return "schwimmen"
    return None


def _hole_distanz_m(aktivitaet: Aktivitaet) -> float:
    """Liest die Distanz in Metern sicher aus (fehlende Werte zaehlen als 0)."""
    wert = getattr(aktivitaet, "distance_m", 0.0)
    if wert is None or isinstance(wert, bool):
        return 0.0
    return max(0.0, float(wert))


def _hole_trainingszeit_s(aktivitaet: Aktivitaet) -> int:
    """Liest die Trainingszeit in Sekunden sicher aus dem Aktivitaetsobjekt."""
    for attribut in ("moving_time_s", "elapsed_time_s", "moving_time", "elapsed_time"):
        wert = getattr(aktivitaet, attribut, None)
        if wert is not None and not isinstance(wert, bool):
            return max(0, int(round(float(wert))))
    return 0


def _berechne_distanzen_fuer_zeitraum(
    start_datum: datetime,
    end_datum: datetime,
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> DistanzAuswertung:
    """Gemeinsame Rechenlogik fuer Wochen- und Monatskilometer (DRY)."""
    alle = _lade_alle_aktivitaeten(datenquelle)
    im_zeitraum = _filtere_zeitraum(alle, start_datum, end_datum)

    summen_m: dict[str, float] = {"rad": 0.0, "laufen": 0.0, "schwimmen": 0.0}
    gesamt_m = 0.0

    for akt in im_zeitraum:
        distanz_m = _hole_distanz_m(akt)
        gesamt_m += distanz_m
        sportart = _bestimme_sportart_key(akt)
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
    *,
    stichtag: datetime | None = None,
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> DistanzAuswertung:
    """Berechnet die Kilometer der aktuellen Kalenderwoche (ab Montag 00:00 Uhr)."""
    ende = _aktueller_stichtag(stichtag)
    start = _wochenanfang_utc(ende)
    return _berechne_distanzen_fuer_zeitraum(start, ende, datenquelle=datenquelle)


def berechne_monatskilometer(
    *,
    stichtag: datetime | None = None,
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> DistanzAuswertung:
    """Berechnet die Kilometer des aktuellen Kalendermonats (ab dem 1. des Monats)."""
    ende = _aktueller_stichtag(stichtag)
    start = _monatsanfang_utc(ende)
    return _berechne_distanzen_fuer_zeitraum(start, ende, datenquelle=datenquelle)


def berechne_wochentrainingszeit(
    *,
    stichtag: datetime | None = None,
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> TrainingszeitAuswertung:
    """Berechnet die Trainingszeit der aktuellen Kalenderwoche gesamt und pro Sportart."""
    ende = _aktueller_stichtag(stichtag)
    start = _wochenanfang_utc(ende)

    alle = _lade_alle_aktivitaeten(datenquelle)
    im_zeitraum = _filtere_zeitraum(alle, start, ende)

    summen_s: dict[str, int] = {"rad": 0, "laufen": 0, "schwimmen": 0}
    gesamt_s = 0

    for akt in im_zeitraum:
        zeit_s = _hole_trainingszeit_s(akt)
        gesamt_s += zeit_s
        sportart = _bestimme_sportart_key(akt)
        if sportart is not None:
            summen_s[sportart] += zeit_s

    return TrainingszeitAuswertung(
        gesamt_sekunden=gesamt_s,
        rad_sekunden=summen_s["rad"],
        laufen_sekunden=summen_s["laufen"],
        schwimmen_sekunden=summen_s["schwimmen"],
        anzahl_aktivitaeten=len(im_zeitraum),
    )


__all__ = [
    "AktivitaetenDatenQuelle",
    "DistanzAuswertung",
    "TrainingszeitAuswertung",
    "formatiere_trainingszeit",
    "berechne_wochenkilometer",
    "berechne_monatskilometer",
    "berechne_wochentrainingszeit",
]