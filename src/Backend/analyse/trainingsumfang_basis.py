# =====================================================
#   Autor:                 Leo
#   Erstellungsdatum:      15.12.2026
#   Zuletzt bearbeitet:    19.12.2026
#   Beschreibung:          Zentrale Datenentnahme aus der Schnittstelle sowie
#                          gemeinsame Zeitraum- und Sportart-Hilfsfunktionen
#                          fuer Distanz- (#124) und Trainingszeitauswertung (#122).
#   Datei:                 trainingsumfang_basis.py
# =====================================================

"""
Stellt die einmalige Datenentnahme aus der zentralen Daten-Schnittstelle sowie
gemeinsame Hilfsfunktionen fuer die Trainingsumfang-Berechnungen bereit.

KI-Hinweis: Dieser Code wurde mit Unterstuetzung von Gemini erstellt.
"""

from __future__ import annotations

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
# SCHNITTSTELLE FUER DATENQUELLE (DEPENDENCY INVERSION)
# =========================================================

class AktivitaetenDatenQuelle(Protocol):
    """Minimale Schnittstelle zum Laden der Aktivitaetenliste (erleichtert Tests)."""

    def aktivitaeten(
        self,
        offset: int = 0,
    ) -> tuple[list[Aktivitaet], int, bool]: ...


# =========================================================
# ZENTRALE DATENENTNAHME
# =========================================================

def lade_alle_aktivitaeten(
    datenquelle: AktivitaetenDatenQuelle = daten,
) -> list[Aktivitaet]:
    """Laedt alle verfuegbaren Aktivitaeten genau einmal ueber das Interface."""
    alle_aktivitaeten: list[Aktivitaet] = []
    offset = 0
    has_more = True

    while has_more:
        seite, next_offset, has_more = datenquelle.aktivitaeten(offset=offset)
        alle_aktivitaeten.extend(seite)
        if not seite or next_offset <= offset:
            break
        offset = next_offset

    return alle_aktivitaeten


# =========================================================
# GEMEINSAME HILFSFUNKTIONEN (SINGLE RESPONSIBILITY & DRY)
# =========================================================

def mit_utc(datum: datetime) -> datetime:
    """Stellt sicher, dass ein Datum fuer Vergleiche immer eine Zeitzone hat."""
    return datum.replace(tzinfo=timezone.utc) if datum.tzinfo is None else datum


def aktueller_stichtag(stichtag: datetime | None) -> datetime:
    """Liefert den uebergebenen Stichtag oder die aktuelle UTC-Zeit."""
    return mit_utc(stichtag) if stichtag is not None else datetime.now(timezone.utc)


def wochenanfang_utc(stichtag: datetime) -> datetime:
    """Berechnet Montag 00:00:00 Uhr der Kalenderwoche des Stichtags."""
    basis = mit_utc(stichtag)
    montag = basis - timedelta(days=basis.weekday())
    return montag.replace(hour=0, minute=0, second=0, microsecond=0)


def monatsanfang_utc(stichtag: datetime) -> datetime:
    """Berechnet den 1. Tag 00:00:00 Uhr des Kalendermonats des Stichtags."""
    basis = mit_utc(stichtag)
    return basis.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def filtere_zeitraum(
    aktivitaeten: Iterable[Aktivitaet],
    start_datum: datetime,
    end_datum: datetime,
) -> list[Aktivitaet]:
    """Filtert alle Aktivitaeten, deren Startdatum im Zeitraum [start, ende] liegt."""
    start_utc = mit_utc(start_datum)
    ende_utc = mit_utc(end_datum)
    gefiltert: list[Aktivitaet] = []

    for akt in aktivitaeten:
        start = getattr(akt, "start_date", None)
        if start is None:
            continue
        akt_datum = mit_utc(start)
        if start_utc <= akt_datum <= ende_utc:
            gefiltert.append(akt)

    return gefiltert


def bestimme_sportart_key(aktivitaet: Aktivitaet) -> str | None:
    """Ordnet eine Aktivitaet den drei Zielsportarten zu (oder None fuer sonstige)."""
    if isinstance(aktivitaet, RadAktivitaet):
        return "rad"
    if isinstance(aktivitaet, LaufAktivitaet):
        return "laufen"
    if isinstance(aktivitaet, SchwimmAktivitaet):
        return "schwimmen"
    return None


__all__ = [
    "AktivitaetenDatenQuelle",
    "lade_alle_aktivitaeten",
    "mit_utc",
    "aktueller_stichtag",
    "wochenanfang_utc",
    "monatsanfang_utc",
    "filtere_zeitraum",
    "bestimme_sportart_key",
]