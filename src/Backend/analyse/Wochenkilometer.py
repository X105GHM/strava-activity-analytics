#Ki-Einsatz: Einhaltung der SOLID-Prinzipien
#            Kommentierung der Funktionen und Klassen
#            Hilfe bei den Schnittstellen
#            Verbesserung der Logik/Code-Struktur

from dataclasses import dataclass
from datetime import date, datetime, timedelta
import math

from ..modelle.datenmodell import (
    Aktivitaet,
    LaufAktivitaet,
    RadAktivitaet,
    SchwimmAktivitaet,
)
from ..schnittstelle.interface import daten


# ==============================================================================
# 1. FRONTEND-SCHNITTSTELLE: ALLE ÜBERGABE- UND RÜCKGABEVARIABLEN IM ÜBERBLICK
# ==============================================================================
# Dieser Block enthält alles, was das Frontend zum Aufrufen und Darstellen
# benötigt, ohne den restlichen Code lesen zu müssen:
#
# A) EINGABEPARAMETER für `berechne_trainingsumfang(...)`:
#    - start_datum : date, datetime oder ISO-String (Standard: 11 Wochen vor end_datum -> 12 Wochen)
#    - end_datum   : date, datetime oder ISO-String (Standard: heutiges Datum)
#    (Der Zeitraum wird automatisch auf volle Kalenderwochen gerundet:
#     Montag der Startwoche bis Sonntag der Endwoche.)
#
# B) RÜCKGABEOBJEKT (`WochenkilometerErgebnis`):
#    Alle vier Wochen-Listen sind gleich lang, chronologisch sortiert (ältester
#    Eintrag zuerst) und gehören über denselben Index `i` zusammen:
#    - Index 0     = älteste Woche im Zeitraum
#    - Index i + 1 = direkt folgende Kalenderwoche (eine Woche später)
#    - Index -1    = neueste Woche im Zeitraum
#
#    - wochen_starts : list[date]  -> X-Achse (Montag der jeweiligen Kalenderwoche)
#    - wk_rad        : list[float] -> Rad-Kilometer pro Woche (0.0 ohne Aktivität)
#    - wk_lauf       : list[float] -> Lauf-Kilometer pro Woche (0.0 ohne Aktivität)
#    - wk_schwimm    : list[float] -> Schwimm-Kilometer pro Woche (0.0 ohne Aktivität)
#
#    Empfohlene Y-Achsen-Obergrenzen in km (höchster Wochenwert aufgerundet):
#    - y_achsen_vorschlag_rad     : float (aufgerundet auf 50-km-Schritte)
#    - y_achsen_vorschlag_lauf    : float (aufgerundet auf 10-km-Schritte)
#    - y_achsen_vorschlag_schwimm : float (aufgerundet auf 5-km-Schritte)
#
#    Beispiel: `wk_rad[i]` gehört zu `wochen_starts[i]`,
#              `wk_rad[i + 1]` ist die Rad-Summe der direkt nächsten Woche.

STANDARD_ANZAHL_WOCHEN = 12


@dataclass
class WochenkilometerErgebnis:
    """Gesamtergebnis mit allen drei Sportarten als parallele Listen (Vektoren)."""
    wochen_starts: list[date]
    wk_rad: list[float]
    wk_lauf: list[float]
    wk_schwimm: list[float]
    y_achsen_vorschlag_rad: float
    y_achsen_vorschlag_lauf: float
    y_achsen_vorschlag_schwimm: float


# ==============================================================================
# 2. RECHENFERTIGE HILFSSTRUKTUR
# ==============================================================================
# Speichert eine gefilterte Aktivität aus `datenmodell.py` mit Sportart,
# zugehörigem Wochenstart (Montag) und umgerechneten Kilometern (`distance_m / 1000`).

@dataclass
class RechenfertigeAktivitaet:
    wochen_start: date      # Zugeordneter Montag der Kalenderwoche
    sportart: str           # "RAD", "LAUF" oder "SCHWIMM"
    kilometer: float        # Distanz in Kilometern (aus `distance_m` umgerechnet)


# ==============================================================================
# 3. HAUPTKLASSE: PARAMETERAUFBEREITUNG & WOCHENAUSWERTUNG
# ==============================================================================
# Verarbeitet alle Rad-, Lauf- und Schwimmaktivitäten im gewählten Zeitraum,
# summiert die Kilometer pro Woche getrennt nach Sportart und berechnet die
# drei Y-Achsen-Vorschläge.

class WochenkilometerAnalyse:
    SCHRITT_RAD = 50.0
    SCHRITT_LAUF = 10.0
    SCHRITT_SCHWIMM = 5.0

    def __init__(
        self,
        aktivitaeten: list[Aktivitaet],
        start_datum: date | datetime | str | None = None,
        end_datum: date | datetime | str | None = None,
    ) -> None:
        self.aktivitaeten = aktivitaeten

        # Enddatum setzen (Standard: heute)
        geparstes_ende = self._parse_datum(end_datum)
        if geparstes_ende is not None:
            rohes_ende = geparstes_ende
        else:
            rohes_ende = date.today()

        # Startdatum setzen (Standard: 12 Wochen inklusive aktueller Woche)
        geparster_start = self._parse_datum(start_datum)
        if geparster_start is not None:
            roher_start = geparster_start
        else:
            roher_start = rohes_ende - timedelta(weeks=STANDARD_ANZAHL_WOCHEN - 1)

        # Falls Start- und Enddatum vertauscht übergeben wurden, tauschen
        if roher_start > rohes_ende:
            roher_start, rohes_ende = rohes_ende, roher_start

        # Zeitraum auf volle Kalenderwochen (Montag bis Sonntag) erweitern,
        # damit die erste und letzte Woche im Diagramm keine Teilwochen sind.
        self.start_datum = self._bestimme_wochen_start(roher_start)
        self.end_datum = self._bestimme_wochen_start(rohes_ende) + timedelta(days=6)

    def _parse_datum(self, wert: date | datetime | str | None) -> date | None:
        """Wandelt datetime, date oder einen Datums-Text in ein reines `date` um."""
        if isinstance(wert, datetime):
            return wert.date()
        if isinstance(wert, date):
            return wert
        if isinstance(wert, str) and wert.strip() != "":
            sauberer_text = wert.strip().replace("Z", "+00:00")
            try:
                return datetime.fromisoformat(sauberer_text).date()
            except ValueError:
                return None
        return None

    def _bestimme_wochen_start(self, datum: date) -> date:
        """Gibt den Montag der Kalenderwoche zurück (Montag = Wochentag 0)."""
        return datum - timedelta(days=datum.weekday())

    def _erzeuge_wochen_raster(self) -> list[date]:
        """Erstellt eine Liste aller Montage von `start_datum` bis `end_datum`."""
        aktueller_montag = self._bestimme_wochen_start(self.start_datum)
        letzter_montag = self._bestimme_wochen_start(self.end_datum)
        wochen_liste: list[date] = []

        while aktueller_montag <= letzter_montag:
            wochen_liste.append(aktueller_montag)
            aktueller_montag += timedelta(weeks=1)

        return wochen_liste

    def _erkenne_sportart(self, akt: Aktivitaet) -> str | None:
        """Ordnet die Aktivität anhand ihrer Klasse einer der drei Sportarten zu."""
        if isinstance(akt, RadAktivitaet):
            return "RAD"
        if isinstance(akt, LaufAktivitaet):
            return "LAUF"
        if isinstance(akt, SchwimmAktivitaet):
            return "SCHWIMM"
        return None

    def _bereite_daten_vor(self) -> list[RechenfertigeAktivitaet]:
        """
        Nimmt alle Rad-, Lauf- und Schwimmaktivitäten im Zeitraum auf
        und rechnet `distance_m` (Meter) in Kilometer um.
        """
        vorbereitet: list[RechenfertigeAktivitaet] = []

        for akt in self.aktivitaeten:
            # 1. Sportart bestimmen (andere Sportarten wie Krafttraining überspringen)
            sportart = self._erkenne_sportart(akt)
            if sportart is None:
                continue

            # 2. Datum aus `akt.start_date` prüfen und Zeitraum filtern
            datum = self._parse_datum(akt.start_date)
            if datum is None:
                continue
            if datum < self.start_datum or datum > self.end_datum:
                continue

            # 3. Distanz aus `akt.distance_m` von Metern in Kilometer umrechnen
            if akt.distance_m is not None and akt.distance_m > 0:
                kilometer = float(akt.distance_m) / 1000.0
            else:
                kilometer = 0.0

            # 4. Rechenfertiges Objekt speichern
            vorbereitet.append(
                RechenfertigeAktivitaet(
                    wochen_start=self._bestimme_wochen_start(datum),
                    sportart=sportart,
                    kilometer=kilometer,
                )
            )

        return vorbereitet

    def _berechne_y_achsen_vorschlag(
        self,
        wochen_liste: list[float],
        rundungs_schritt: float,
    ) -> float:
        """
        Sucht den höchsten Wochenwert in der Liste und rundet ihn auf das
        nächste Vielfache von `rundungs_schritt` (50, 10 oder 5 km) auf.
        """
        hoechster_wert = 0.0
        for km in wochen_liste:
            if km > hoechster_wert:
                hoechster_wert = km

        if hoechster_wert <= 0.0:
            return rundungs_schritt

        anzahl_schritte = math.ceil(hoechster_wert / rundungs_schritt)
        return float(anzahl_schritte * rundungs_schritt)

    def auswerten(self) -> WochenkilometerErgebnis:
        """
        Summiert die Kilometer pro Woche für Rad, Laufen und Schwimmen getrennt
        und gibt alle Ergebnisse als parallele Listen (Vektoren) zurück.
        """
        wochen_starts = self._erzeuge_wochen_raster()
        rechenfertige_aktivitaeten = self._bereite_daten_vor()

        # 1. Alle Wochen mit 0.0 km vorbefüllen (leere Wochen -> 0.0)
        summen_rad: dict[date, float] = {}
        summen_lauf: dict[date, float] = {}
        summen_schwimm: dict[date, float] = {}

        for montag in wochen_starts:
            summen_rad[montag] = 0.0
            summen_lauf[montag] = 0.0
            summen_schwimm[montag] = 0.0

        # 2. Kilometer je nach Sportart zur passenden Woche addieren
        for eintrag in rechenfertige_aktivitaeten:
            if eintrag.wochen_start not in summen_rad:
                continue

            if eintrag.sportart == "RAD":
                summen_rad[eintrag.wochen_start] += eintrag.kilometer
            elif eintrag.sportart == "LAUF":
                summen_lauf[eintrag.wochen_start] += eintrag.kilometer
            elif eintrag.sportart == "SCHWIMM":
                summen_schwimm[eintrag.wochen_start] += eintrag.kilometer

        # 3. Dictionaries in parallele Listen (Vektoren) umwandeln
        wk_rad: list[float] = []
        wk_lauf: list[float] = []
        wk_schwimm: list[float] = []

        for montag in wochen_starts:
            wk_rad.append(round(summen_rad[montag], 2))
            wk_lauf.append(round(summen_lauf[montag], 2))
            wk_schwimm.append(round(summen_schwimm[montag], 2))

        # 4. Y-Achsen-Vorschläge getrennt berechnen
        y_rad = self._berechne_y_achsen_vorschlag(wk_rad, self.SCHRITT_RAD)
        y_lauf = self._berechne_y_achsen_vorschlag(wk_lauf, self.SCHRITT_LAUF)
        y_schwimm = self._berechne_y_achsen_vorschlag(wk_schwimm, self.SCHRITT_SCHWIMM)

        return WochenkilometerErgebnis(
            wochen_starts=wochen_starts,
            wk_rad=wk_rad,
            wk_lauf=wk_lauf,
            wk_schwimm=wk_schwimm,
            y_achsen_vorschlag_rad=y_rad,
            y_achsen_vorschlag_lauf=y_lauf,
            y_achsen_vorschlag_schwimm=y_schwimm,
        )


# ==============================================================================
# 4. EINSTIEGSFUNKTION FÜR DAS FRONTEND (DATENZUGRIFF ÜBER interface.py)
# ==============================================================================
# Lädt die Aktivitäten ausschließlich über die gemeinsame `daten`-Instanz
# (blockweise à 25 Aktivitäten) und gibt die Werte aller drei Sportarten zurück.

def berechne_trainingsumfang(
    start_datum: date | datetime | str | None = None,
    end_datum: date | datetime | str | None = None,
) -> WochenkilometerErgebnis:
    aktivitaeten, next_offset, has_more = daten.aktivitaeten()
    alle_aktivitaeten = list(aktivitaeten)

    while has_more:
        weitere, next_offset, has_more = daten.aktivitaeten(offset=next_offset)
        alle_aktivitaeten.extend(weitere)

    analyse = WochenkilometerAnalyse(
        aktivitaeten=alle_aktivitaeten,
        start_datum=start_datum,
        end_datum=end_datum,
    )
    return analyse.auswerten()