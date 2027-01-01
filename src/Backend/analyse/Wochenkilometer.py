from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import Enum
import math
from typing import Protocol

from ..modelle.datenmodell import (
    Aktivitaet,
    LaufAktivitaet,
    RadAktivitaet,
    SchwimmAktivitaet,
)
from ..schnittstelle.interface import daten


# ==============================================================================
# 1. KONSTANTEN, ENUMS & FRONTEND-SCHNITTSTELLE
# ==============================================================================
STANDARD_ANZAHL_WOCHEN = 12


class Sportart(Enum):
    """Unterstützte Sportarten für die Wochenauswertung."""
    RAD = "RAD"
    LAUF = "LAUF"
    SCHWIMM = "SCHWIMM"


class Zeiteinheit(Enum):
    """Unterstützte Zeiteinheiten für die Auswertung (aktuell nur Wochen)."""
    WOCHE = "WOCHE"


class Kennzahl(Enum):
    """Unterstützte Kennzahlen für die Auswertung."""
    STRECKE = "STRECKE"
    ZEIT = "ZEIT"


SPORTART_KLASSEN: dict[type[Aktivitaet], Sportart] = {
    RadAktivitaet: Sportart.RAD,
    LaufAktivitaet: Sportart.LAUF,
    SchwimmAktivitaet: Sportart.SCHWIMM,
}

Y_ACHSEN_SCHRITTE_STRECKE: dict[Sportart, float] = {
    Sportart.RAD: 50.0,
    Sportart.LAUF: 10.0,
    Sportart.SCHWIMM: 5.0,
}

Y_ACHSEN_SCHRITTE_ZEIT: dict[Sportart, float] = {
    Sportart.RAD: 1.0,
    Sportart.LAUF: 10.0 / 60.0,
    Sportart.SCHWIMM: 10.0 / 60.0,
}


@dataclass(frozen=True)
class WochenkilometerErgebnis:
    """Gesamtergebnis mit Distanz (km) und Dauer (h) als parallele Listen (Vektoren).

    Alle Listen sind gleich lang, chronologisch sortiert (ältester Eintrag zuerst)
    und gehören über denselben Index `i` zusammen.
    """
    wochen_starts: list[date]

    wk_rad: list[float]
    wk_lauf: list[float]
    wk_schwimm: list[float]

    dauer_rad: list[float]
    dauer_lauf: list[float]
    dauer_schwimm: list[float]

    y_achsen_vorschlag_rad_strecke: float
    y_achsen_vorschlag_lauf_strecke: float
    y_achsen_vorschlag_schwimm_strecke: float

    y_achsen_vorschlag_rad_zeit: float
    y_achsen_vorschlag_lauf_zeit: float
    y_achsen_vorschlag_schwimm_zeit: float


@dataclass(frozen=True)
class RechenfertigeAktivitaet:
    """Gefilterte Aktivität mit Wochenstart (Montag), Distanz (km) und Dauer (h)."""
    wochen_start: date
    sportart: Sportart
    kilometer: float
    stunden: float


class AktivitaetenQuelle(Protocol):
    """Schnittstelle für paginierte Aktivitäts-Datenquellen."""
    def aktivitaeten(self, offset: int = 0) -> tuple[list[Aktivitaet], int, bool]:
        ...


# ==============================================================================
# 2. REINE HILFSFUNKTIONEN (VALIDIERUNG, DATUM & SKALIERUNG)
# ==============================================================================

def _validiere_enum_wert(
    wert: Enum | str,
    enum_klasse: type[Enum],
    bezeichnung: str,
) -> Enum:
    """Prüft, ob `wert` ein gültiges Mitglied von `enum_klasse` ist."""
    if isinstance(wert, enum_klasse):
        return wert
    if isinstance(wert, str):
        normalisiert = wert.strip().upper()
        for mitglied in enum_klasse:
            if mitglied.value == normalisiert:
                return mitglied

    erlaubt = ", ".join(m.value for m in enum_klasse)
    raise ValueError(
        f"Unbekannte {bezeichnung}: {wert!r}. Erlaubte Werte: {erlaubt}."
    )


def validiere_zeiteinheit(zeiteinheit: Zeiteinheit | str) -> Zeiteinheit:
    """Validiert die Zeiteinheit ('WOCHE'). Wirft ValueError bei unbekanntem Wert."""
    return _validiere_enum_wert(zeiteinheit, Zeiteinheit, "Zeiteinheit")  # type: ignore[return-value]


def validiere_sportart(sportart: Sportart | str) -> Sportart:
    """Validiert die Sportart ('RAD', 'LAUF', 'SCHWIMM'). Wirft ValueError bei unbekanntem Wert."""
    return _validiere_enum_wert(sportart, Sportart, "Sportart")  # type: ignore[return-value]


def validiere_kennzahl(kennzahl: Kennzahl | str) -> Kennzahl:
    """Validiert die Kennzahl ('STRECKE', 'ZEIT'). Wirft ValueError bei unbekanntem Wert."""
    return _validiere_enum_wert(kennzahl, Kennzahl, "Kennzahl")  # type: ignore[return-value]


def parse_datum(wert: date | datetime | str | None) -> date | None:
    """Wandelt datetime, date oder einen ISO-Datumsstring in ein `date` um."""
    if isinstance(wert, datetime):
        return wert.date()
    if isinstance(wert, date):
        return wert
    if isinstance(wert, str) and wert.strip():
        sauberer_text = wert.strip().replace("Z", "+00:00")
        try:
            return datetime.fromisoformat(sauberer_text).date()
        except ValueError:
            return None
    return None


def bestimme_wochen_start(datum: date) -> date:
    """Gibt den Montag der Kalenderwoche zurück (Montag = Wochentag 0)."""
    return datum - timedelta(days=datum.weekday())


def berechne_y_achsen_vorschlag(
    wochen_liste: list[float],
    rundungs_schritt: float,
) -> float:
    """Rundet den höchsten Wochenwert auf das nächste Vielfache von `rundungs_schritt` auf."""
    hoechster_wert = max(wochen_liste, default=0.0)
    if hoechster_wert <= 0.0:
        return round(rundungs_schritt, 2)
    anzahl_schritte = math.ceil(hoechster_wert / rundungs_schritt)
    return round(float(anzahl_schritte * rundungs_schritt), 2)


# ==============================================================================
# 3. HAUPTKLASSE: PARAMETERAUFBEREITUNG & WOCHENAUSWERTUNG
# ==============================================================================

class WochenkilometerAnalyse:
    """Verarbeitet Rad-, Lauf- und Schwimmaktivitäten zu Wochenkilometern und -stunden."""

    def __init__(
        self,
        aktivitaeten: list[Aktivitaet],
        start_datum: date | datetime | str | None = None,
        end_datum: date | datetime | str | None = None,
        sportart_mapping: dict[type[Aktivitaet], Sportart] | None = None,
        zeiteinheit: Zeiteinheit | str = Zeiteinheit.WOCHE,
        kennzahl: Kennzahl | str = Kennzahl.STRECKE,
        sportart: Sportart | str | None = None,
    ) -> None:
        self.zeiteinheit = validiere_zeiteinheit(zeiteinheit)
        self.kennzahl = validiere_kennzahl(kennzahl)
        self.sportart = validiere_sportart(sportart) if sportart is not None else None

        self.aktivitaeten = aktivitaeten
        self._sportart_mapping = sportart_mapping or SPORTART_KLASSEN

        rohes_ende = parse_datum(end_datum) or date.today()
        roher_start = parse_datum(start_datum) or (
            rohes_ende - timedelta(weeks=STANDARD_ANZAHL_WOCHEN - 1)
        )

        if roher_start > rohes_ende:
            roher_start, rohes_ende = rohes_ende, roher_start

        self.start_datum = bestimme_wochen_start(roher_start)
        self.end_datum = bestimme_wochen_start(rohes_ende) + timedelta(days=6)

    def _erzeuge_wochen_raster(self) -> list[date]:
        """Erstellt die chronologische Liste aller Montage im Zeitraum."""
        wochen: list[date] = []
        aktuell = self.start_datum
        letzter_montag = bestimme_wochen_start(self.end_datum)

        while aktuell <= letzter_montag:
            wochen.append(aktuell)
            aktuell += timedelta(weeks=1)
        return wochen

    def _erkenne_sportart(self, akt: Aktivitaet) -> Sportart | None:
        """Ordnet die Aktivität anhand des Mappings einer Sportart zu."""
        for klasse, sportart in self._sportart_mapping.items():
            if isinstance(akt, klasse):
                return sportart
        return None

    def _bereite_daten_vor(self) -> list[RechenfertigeAktivitaet]:
        """Filtert relevante Aktivitäten im Zeitraum und rechnet Meter in km sowie Sekunden in h um."""
        vorbereitet: list[RechenfertigeAktivitaet] = []

        for akt in self.aktivitaeten:
            sportart = self._erkenne_sportart(akt)
            if sportart is None:
                continue

            if self.sportart is not None and sportart != self.sportart:
                continue

            datum = parse_datum(akt.start_date)
            if datum is None or not (self.start_datum <= datum <= self.end_datum):
                continue

            kilometer = (
                float(akt.distance_m) / 1000.0
                if akt.distance_m is not None and akt.distance_m > 0
                else 0.0
            )
            rohe_dauer = akt.duration_s
            stunden = (
                float(rohe_dauer) / 3600.0
                if rohe_dauer is not None and rohe_dauer > 0
                else 0.0
            )

            vorbereitet.append(
                RechenfertigeAktivitaet(
                    wochen_start=bestimme_wochen_start(datum),
                    sportart=sportart,
                    kilometer=kilometer,
                    stunden=stunden,
                )
            )
        return vorbereitet

    def auswerten(self) -> WochenkilometerErgebnis:
        """Summiert Strecke (km) und Zeit (h) pro Woche getrennt nach Sportart."""
        wochen_starts = self._erzeuge_wochen_raster()

        summen_km: dict[Sportart, dict[date, float]] = {
            sportart: {montag: 0.0 for montag in wochen_starts}
            for sportart in Sportart
        }
        summen_h: dict[Sportart, dict[date, float]] = {
            sportart: {montag: 0.0 for montag in wochen_starts}
            for sportart in Sportart
        }

        for eintrag in self._bereite_daten_vor():
            if eintrag.wochen_start in summen_km[eintrag.sportart]:
                summen_km[eintrag.sportart][eintrag.wochen_start] += eintrag.kilometer
                summen_h[eintrag.sportart][eintrag.wochen_start] += eintrag.stunden

        def _zu_vektor(quelle: dict[Sportart, dict[date, float]], sportart: Sportart) -> list[float]:
            return [round(quelle[sportart][m], 2) for m in wochen_starts]

        wk_rad = _zu_vektor(summen_km, Sportart.RAD)
        wk_lauf = _zu_vektor(summen_km, Sportart.LAUF)
        wk_schwimm = _zu_vektor(summen_km, Sportart.SCHWIMM)

        dauer_rad = _zu_vektor(summen_h, Sportart.RAD)
        dauer_lauf = _zu_vektor(summen_h, Sportart.LAUF)
        dauer_schwimm = _zu_vektor(summen_h, Sportart.SCHWIMM)

        return WochenkilometerErgebnis(
            wochen_starts=wochen_starts,
            wk_rad=wk_rad,
            wk_lauf=wk_lauf,
            wk_schwimm=wk_schwimm,
            dauer_rad=dauer_rad,
            dauer_lauf=dauer_lauf,
            dauer_schwimm=dauer_schwimm,
            y_achsen_vorschlag_rad_strecke=berechne_y_achsen_vorschlag(
                wk_rad, Y_ACHSEN_SCHRITTE_STRECKE[Sportart.RAD]
            ),
            y_achsen_vorschlag_lauf_strecke=berechne_y_achsen_vorschlag(
                wk_lauf, Y_ACHSEN_SCHRITTE_STRECKE[Sportart.LAUF]
            ),
            y_achsen_vorschlag_schwimm_strecke=berechne_y_achsen_vorschlag(
                wk_schwimm, Y_ACHSEN_SCHRITTE_STRECKE[Sportart.SCHWIMM]
            ),
            y_achsen_vorschlag_rad_zeit=berechne_y_achsen_vorschlag(
                dauer_rad, Y_ACHSEN_SCHRITTE_ZEIT[Sportart.RAD]
            ),
            y_achsen_vorschlag_lauf_zeit=berechne_y_achsen_vorschlag(
                dauer_lauf, Y_ACHSEN_SCHRITTE_ZEIT[Sportart.LAUF]
            ),
            y_achsen_vorschlag_schwimm_zeit=berechne_y_achsen_vorschlag(
                dauer_schwimm, Y_ACHSEN_SCHRITTE_ZEIT[Sportart.SCHWIMM]
            ),
        )


# ==============================================================================
# 4. EINSTIEGSFUNKTION FÜR DAS FRONTEND
# ==============================================================================

def berechne_trainingsumfang(
    start_datum: date | datetime | str | None = None,
    end_datum: date | datetime | str | None = None,
    daten_quelle: AktivitaetenQuelle = daten,
    zeiteinheit: Zeiteinheit | str = Zeiteinheit.WOCHE,
    kennzahl: Kennzahl | str = Kennzahl.STRECKE,
    sportart: Sportart | str | None = None,
) -> WochenkilometerErgebnis:
    """Lädt alle Aktivitäten paginiert über `daten_quelle` und wertet sie aus."""
    validierte_zeiteinheit = validiere_zeiteinheit(zeiteinheit)
    validierte_kennzahl = validiere_kennzahl(kennzahl)
    validierte_sportart = validiere_sportart(sportart) if sportart is not None else None

    aktivitaeten, next_offset, has_more = daten_quelle.aktivitaeten()
    alle_aktivitaeten = list(aktivitaeten)
    letzter_offset = 0

    while has_more:
        if next_offset == letzter_offset:
            raise RuntimeError(
                f"Paginierung abgebrochen: offset blieb unverändert bei {next_offset}."
            )
        letzter_offset = next_offset
        weitere, next_offset, has_more = daten_quelle.aktivitaeten(offset=next_offset)
        alle_aktivitaeten.extend(weitere)

    return WochenkilometerAnalyse(
        aktivitaeten=alle_aktivitaeten,
        start_datum=start_datum,
        end_datum=end_datum,
        zeiteinheit=validierte_zeiteinheit,
        kennzahl=validierte_kennzahl,
        sportart=validierte_sportart,
    ).auswerten()