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
#    - sportart    : "Radfahren", "Laufen" oder "Schwimmen"   (Standard: "Radfahren")
#    - start_datum : date, datetime oder ISO-String           (Standard: 9 Wochen vor end_datum -> 10 Wochen)
#    - end_datum   : date, datetime oder ISO-String           (Standard: heutiges Datum)
#
# B) RÜCKGABEOBJEKT (`WochenkilometerErgebnis`):
#    - wochen_werte        : Liste von `WochenWert`-Objekten für X- und Y-Achse:
#                            * eintrag.wochen_start (date)  -> X-Achse (immer Montag der Kalenderwoche)
#                            * eintrag.kilometer (float)    -> Y-Achse (summierte Distanz in km; 0.0 ohne Aktivität)
#    - Y_Achsen_Vorschlag  : float -> Empfohlene Obergrenze für die Y-Achse in km
#                            (höchste Wochensumme aufgerundet auf das nächste Vielfache von
#                             50 km bei Radfahren, 10 km bei Laufen, 5 km bei Schwimmen)
#    - sportart            : str -> Die ausgewertete Sportart ("Radfahren", "Laufen" oder "Schwimmen")

STANDARD_SPORTART = "Radfahren"
STANDARD_ANZAHL_WOCHEN = 10


@dataclass
class WochenWert:
    """Einzelner Datenpunkt einer Kalenderwoche für X- und Y-Achse im Frontend."""
    wochen_start: date      # X-Achse: Montag der jeweiligen Kalenderwoche
    kilometer: float        # Y-Achse: Summierte Wochenkilometer (0.0, falls keine Aktivität)


@dataclass
class WochenkilometerErgebnis:
    """Gesamtergebnis für die Übersichtsgrafik im Frontend."""
    wochen_werte: list[WochenWert]
    Y_Achsen_Vorschlag: float
    sportart: str


# ==============================================================================
# 2. RECHENFERTIGE HILFSSTRUKTUR
# ==============================================================================
# Speichert eine gefilterte Aktivität aus `datenmodell.py` mit bereits berechnetem
# Wochenstart (Montag) und umgerechneten Kilometern (`distance_m / 1000`).

@dataclass
class RechenfertigeAktivitaet:
    wochen_start: date      # Zugeordneter Montag der Kalenderwoche
    kilometer: float        # Distanz in Kilometern (aus `distance_m` umgerechnet)


# ==============================================================================
# 3. HAUPTKLASSE: PARAMETERAUFBEREITUNG & WOCHENAUSWERTUNG
# ==============================================================================
# Prüft die Frontend-Parameter, filtert die Aktivitäten nach Sportart und
# Zeitraum, summiert die Kilometer pro Woche und berechnet den Y-Achsen-Vorschlag.

class WochenkilometerAnalyse:
    # Rundungsschritte in km für `Y_Achsen_Vorschlag` je Sportart
    Y_ACHSEN_SCHRITTE = {
        "Radfahren": 50.0,
        "Laufen": 10.0,
        "Schwimmen": 5.0,
    }

    def __init__(
        self,
        aktivitaeten: list[Aktivitaet],
        sportart: str = STANDARD_SPORTART,
        start_datum: date | datetime | str | None = None,
        end_datum: date | datetime | str | None = None,
    ) -> None:
        self.aktivitaeten = aktivitaeten
        self.sportart = self._normalisiere_sportart(sportart)

        # Enddatum setzen (Standard: heute)
        geparstes_ende = self._parse_datum(end_datum)
        if geparstes_ende is not None:
            self.end_datum = geparstes_ende
        else:
            self.end_datum = date.today()

        # Startdatum setzen (Standard: 10 Wochen inklusive aktueller Woche)
        geparster_start = self._parse_datum(start_datum)
        if geparster_start is not None:
            self.start_datum = geparster_start
        else:
            self.start_datum = self.end_datum - timedelta(weeks=STANDARD_ANZAHL_WOCHEN - 1)

        # Falls Start- und Enddatum vertauscht übergeben wurden, tauschen
        if self.start_datum > self.end_datum:
            self.start_datum, self.end_datum = self.end_datum, self.start_datum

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

    def _normalisiere_sportart(self, wert: str) -> str:
        """Vereinheitlicht die Schreibweise der übergebenen Sportart."""
        text = wert.strip().lower()
        if text in ("radfahren", "rad", "ride"):
            return "Radfahren"
        if text in ("laufen", "lauf", "run"):
            return "Laufen"
        if text in ("schwimmen", "schwim", "swim"):
            return "Schwimmen"
        raise ValueError(f"Ungültige Sportart: {wert!r}. Erlaubt: 'Radfahren', 'Laufen', 'Schwimmen'.")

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

    def _ist_passende_sportart(self, akt: Aktivitaet) -> bool:
        """Prüft anhand der Datenmodell-Klassen, ob die Aktivität zur Sportart passt."""
        if self.sportart == "Radfahren":
            return isinstance(akt, RadAktivitaet)
        if self.sportart == "Laufen":
            return isinstance(akt, LaufAktivitaet)
        if self.sportart == "Schwimmen":
            return isinstance(akt, SchwimmAktivitaet)
        return False

    def _bereite_daten_vor(self) -> list[RechenfertigeAktivitaet]:
        """
        Filtert alle Aktivitäten nach Sportart und Zeitraum und rechnet
        `distance_m` (Meter) in Kilometer um.
        """
        vorbereitet: list[RechenfertigeAktivitaet] = []

        for akt in self.aktivitaeten:
            # 1. Nur Aktivitäten der gewünschten Sportart berücksichtigen
            if not self._ist_passende_sportart(akt):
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
                    kilometer=kilometer,
                )
            )

        return vorbereitet

    def _berechne_y_achsen_vorschlag(
        self,
        summen_je_woche: dict[date, float],
        rundungs_schritt: float,
    ) -> float:
        """
        Sucht die höchste Wochenkilometersumme und rundet sie auf das nächste
        Vielfache von `rundungs_schritt` (50 km, 10 km oder 5 km) auf.
        """
        hoechster_wert = 0.0
        for wochen_km in summen_je_woche.values():
            if wochen_km > hoechster_wert:
                hoechster_wert = wochen_km

        # Falls keine Kilometer vorhanden sind, mindestens einen Schritt als Y-Achse nutzen
        if hoechster_wert <= 0.0:
            return rundungs_schritt

        anzahl_schritte = math.ceil(hoechster_wert / rundungs_schritt)
        return float(anzahl_schritte * rundungs_schritt)

    def auswerten(self) -> WochenkilometerErgebnis:
        """
        Summiert die Kilometer pro Woche, berechnet den Y-Achsen-Vorschlag
        und gibt das fertige Ergebnisobjekt für das Frontend zurück.
        """
        wochen_starts = self._erzeuge_wochen_raster()
        rechenfertige_aktivitaeten = self._bereite_daten_vor()
        rundungs_schritt = self.Y_ACHSEN_SCHRITTE[self.sportart]

        # 1. Alle Wochen im Zeitraum mit 0.0 km vorbefüllen (leere Wochen -> 0.0)
        summen_je_woche: dict[date, float] = {}
        for montag in wochen_starts:
            summen_je_woche[montag] = 0.0

        # 2. Kilometer jeder vorbereiteten Aktivität zur passenden Woche addieren
        for eintrag in rechenfertige_aktivitaeten:
            if eintrag.wochen_start in summen_je_woche:
                summen_je_woche[eintrag.wochen_start] += eintrag.kilometer

        # 3. Y-Achsen-Vorschlag auf Basis der höchsten Wochensumme berechnen
        y_achsen_vorschlag = self._berechne_y_achsen_vorschlag(
            summen_je_woche=summen_je_woche,
            rundungs_schritt=rundungs_schritt,
        )

        # 4. Ergebnisliste für das Frontend zusammenbauen
        wochen_werte: list[WochenWert] = []
        for montag in wochen_starts:
            wochen_werte.append(
                WochenWert(
                    wochen_start=montag,
                    kilometer=round(summen_je_woche[montag], 2),
                )
            )

        return WochenkilometerErgebnis(
            wochen_werte=wochen_werte,
            Y_Achsen_Vorschlag=y_achsen_vorschlag,
            sportart=self.sportart,
        )


# ==============================================================================
# 4. EINSTIEGSFUNKTION FÜR DAS FRONTEND (DATENZUGRIFF ÜBER interface.py)
# ==============================================================================
# Lädt die Aktivitäten ausschließlich über die gemeinsame `daten`-Instanz
# (blockweise à 25 Aktivitäten) und startet die Wochenkilometer-Auswertung.

def berechne_trainingsumfang(
    sportart: str = STANDARD_SPORTART,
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
        sportart=sportart,
        start_datum=start_datum,
        end_datum=end_datum,
    )
    return analyse.auswerten()