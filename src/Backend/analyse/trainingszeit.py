# =====================================================
#   Autor:                 Leo
#   Erstellungsdatum:      15.12.2026
#   Zuletzt bearbeitet:    19.12.2026
#   Beschreibung:          Berechnet die woechentliche Trainingszeit (#122)
#                          gesamt und getrennt nach Radfahren, Laufen
#                          und Schwimmen auf Basis eines uebergebenen
#                          Aktivitaeten-Datensatzes.
#   Datei:                 trainingszeit.py
# =====================================================

"""
Berechnet die woechentliche Trainingszeit auf Basis eines einmalig
geladenen Aktivitaeten-Datensatzes.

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
    wochenanfang_utc,
)


# =========================================================
# DATENMODELL (RUECKGABEWERT FUER STREAMLIT)
# =========================================================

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
# HILFSFUNKTIONEN
# =========================================================

def formatiere_trainingszeit(sekunden: float | int) -> str:
    """Formatiert Sekunden als 'Xh Ym' (z. B. '8h 15m', bei 0 -> '0h 0m')."""
    sichere_sekunden = max(0, int(round(sekunden)))
    gesamt_minuten = sichere_sekunden // 60
    stunden, minuten = divmod(gesamt_minuten, 60)
    return f"{stunden}h {minuten}m"


def _hole_trainingszeit_s(aktivitaet: Aktivitaet) -> int:
    """Liest die Trainingszeit in Sekunden sicher aus dem Aktivitaetsobjekt."""
    for attribut in ("moving_time_s", "elapsed_time_s", "moving_time", "elapsed_time"):
        wert = getattr(aktivitaet, attribut, None)
        if wert is not None and not isinstance(wert, bool):
            return max(0, int(round(float(wert))))
    return 0


# =========================================================
# OEFFENTLICHE HAUPTFUNKTION
# =========================================================

def berechne_wochentrainingszeit(
    aktivitaeten: Iterable[Aktivitaet],
    *,
    stichtag: datetime | None = None,
) -> TrainingszeitAuswertung:
    """Berechnet die Trainingszeit der aktuellen Kalenderwoche gesamt und pro Sportart."""
    ende = aktueller_stichtag(stichtag)
    start = wochenanfang_utc(ende)

    im_zeitraum = filtere_zeitraum(aktivitaeten, start, ende)

    summen_s: dict[str, int] = {"rad": 0, "laufen": 0, "schwimmen": 0}
    gesamt_s = 0

    for akt in im_zeitraum:
        zeit_s = _hole_trainingszeit_s(akt)
        gesamt_s += zeit_s
        sportart = bestimme_sportart_key(akt)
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
    "TrainingszeitAuswertung",
    "formatiere_trainingszeit",
    "berechne_wochentrainingszeit",
]