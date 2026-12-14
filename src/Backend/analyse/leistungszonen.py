# =====================================================
#   Autor:                 Leo
#   Erstellungsdatum:      25.11.2026
#   Zuletzt bearbeitet:    10.12.2026
#   Beschreibung:          7-Zonen-Leistungsmodell nach Coggan (Strava-Logik)
#                          fuer einzelne Aktivitaeten und Zeitraeume.
#   Datei:                 leistungszonen.py
# =====================================================

"""
Berechnet das 7-Zonen-Leistungsmodell nach Coggan (Z1 bis Z7) auf Basis
eines einstellbaren FTP-Wertes (Standard: 250 W) nach Strava-Logik.

Ausgewertet werden die Messpunkte einer einzelnen Aktivität oder mehrerer
Aktivitäten über einen wählbaren Zeitraum (z. B. 30, 90 oder 180 Tage).
Echte Wattwerte (watts) haben Vorrang vor Schätzdaten (watts_calc); kurze
Sensor-Peaks werden über 3 Punkte geglättet und echte Stillstände
(z. B. Ampelstopps) herausgefiltert.

KI-Hinweis: Dieser Code wurde mit Unterstützung von Gemini erstellt und überarbeitet.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from math import isfinite
from typing import Iterable, Protocol, Sequence

from ..modelle.datenmodell import Aktivitaet, Messpunkt
from ..schnittstelle.interface import daten

# =========================================================
# KONSTANTEN
# =========================================================

DEFAULT_FTP_WATTS: float = 250.0
DEFAULT_SMOOTHING_WINDOW: int = 3  # 3-Punkte-Mittelwert gegen kurze Sensor-Peaks
MAX_ZEITLUECKE_S: float = 15.0  # Ab > 15 s Abstand wird ein neuer Abschnitt begonnen

# Einzige Quelle fuer die 7 Coggan-Zonen: (Kuerzel, Name, oberer FTP-Faktor oder None)
_COGGAN_ZONEN: tuple[tuple[str, str, float | None], ...] = (
    ("Z1", "Aktive Erholung", 0.55),
    ("Z2", "Ausdauer", 0.75),
    ("Z3", "Tempo", 0.90),
    ("Z4", "Laktatschwelle", 1.05),
    ("Z5", "VO2max", 1.20),
    ("Z6", "Anaerobe Kapazitaet", 1.50),
    ("Z7", "Neuromuskulaere Leistung", None),
)


# =========================================================
# SCHNITTSTELLE FUER DATENQUELLE (DEPENDENCY INVERSION)
# =========================================================


class LeistungsDatenQuelle(Protocol):
    """Minimale Schnittstelle fuer das Nachladen von Aktivitaeten und Messpunkten."""

    def aktivitaet(self, activity_id: int) -> Aktivitaet:
        """Lädt die Aktivität zur angegebenen ID."""

    def messpunkte(self, activity_id: int) -> Sequence[Messpunkt]:
        """Lädt die Messpunkte zur angegebenen Aktivität."""


# =========================================================
# DATENMODELLE
# =========================================================


@dataclass(frozen=True)
class Zonengrenze:
    """Watt-Grenzen einer einzelnen Zone fuer einen bestimmten FTP."""

    zone: str
    name: str
    min_watts: int
    max_watts: int | None  # None bei Z7 (nach oben offen)

    @property
    def text(self) -> str:
        """Gibt den Wattbereich für die Anzeige aus."""
        if self.max_watts is None:
            return f"{self.min_watts} W+"
        return f"{self.min_watts}-{self.max_watts} W"


@dataclass(kw_only=True)
class Leistungszone:  # pylint: disable=too-many-instance-attributes
    """Ergebnis einer einzelnen Leistungszone (Z1 bis Z7) fuer das Frontend."""

    zone: str
    name: str
    min_watts: int
    max_watts: int | None
    watt_bereich_text: str
    sekunden: float
    prozent: float
    prozent_gerundet: int

    @property
    def zeit_formatiert(self) -> str:
        """Formatiert die Zeit in dieser Zone."""
        gesamt = int(round(self.sekunden))
        stunden, rest = divmod(gesamt, 3600)
        minuten, sek = divmod(rest, 60)
        return f"{stunden}:{minuten:02d}:{sek:02d}" if stunden else f"{minuten}:{sek:02d}"


@dataclass(kw_only=True)
class LeistungszonenAuswertung:
    """Gesamtergebnis fuer eine Aktivitaet oder einen Zeitraum."""

    ftp_watts: float
    gesamt_sekunden: float
    ausgewertete_aktivitaeten: int
    zonen: list[Leistungszone] = field(default_factory=list)
    hinweis: str | None = None

    @property
    def hat_daten(self) -> bool:
        """Gibt an, ob Zeit in mindestens einer Zone erfasst wurde."""
        return self.gesamt_sekunden > 0.0

    def als_tabelle(self) -> list[dict[str, object]]:
        """Gibt alle Zonen als flache Liste fuer pandas/Streamlit zurueck."""
        return [
            {
                "Zone": z.zone,
                "Bezeichnung": z.name,
                "Bereich": z.watt_bereich_text,
                "Zeit": z.zeit_formatiert,
                "Sekunden": round(z.sekunden, 1),
                "Prozent": z.prozent_gerundet,
            }
            for z in self.zonen
        ]


# =========================================================
# ZONENGRENZEN & HILFSFUNKTIONEN
# =========================================================


def _pruefe_ftp(ftp: float) -> float:
    if isinstance(ftp, bool) or not isinstance(ftp, (int, float)):
        raise TypeError("Der FTP-Wert muss eine Zahl sein.")
    wert = float(ftp)
    if not isfinite(wert) or wert <= 0:
        raise ValueError("Der FTP-Wert muss groesser als 0 Watt sein.")
    return wert


def berechne_zonengrenzen(ftp: float = DEFAULT_FTP_WATTS) -> list[Zonengrenze]:
    """Erzeugt die lueckenlosen Strava-Wattbereiche fuer Z1 bis Z7."""
    ftp_val = _pruefe_ftp(ftp)
    grenzen: list[Zonengrenze] = []
    vorherige_obergrenze = -1

    for index, (zone_id, name, faktor) in enumerate(_COGGAN_ZONEN):
        untere_grenze = 0 if index == 0 else vorherige_obergrenze + 1
        if faktor is not None:
            obere_grenze = max(untere_grenze, int(round(ftp_val * faktor)))
            vorherige_obergrenze = obere_grenze
        else:
            obere_grenze = None

        grenzen.append(
            Zonengrenze(
                zone=zone_id,
                name=name,
                min_watts=untere_grenze,
                max_watts=obere_grenze,
            )
        )

    return grenzen


def _bestimme_zonen_index(watt: float, grenzen: Sequence[Zonengrenze]) -> int:
    """Ordnet einen Wattwert dem passenden Zonen-Index (0 bis 6) zu."""
    wert = max(0.0, watt)
    for index, grenze in enumerate(grenzen):
        # +0.5 ordnet Kommawerte passend zur gerundeten Ganzzahl-Anzeige ein
        if grenze.max_watts is None or wert < grenze.max_watts + 0.5:
            return index
    return len(grenzen) - 1


def _extrahiere_watt(punkt: Messpunkt) -> float | None:
    """Bevorzugt echten Leistungsmesser (watts), nutzt sonst Strava-Schaetzung (watts_calc)."""
    roh = getattr(punkt, "watts", None)
    if roh is None:
        roh = getattr(punkt, "watts_calc", None)
    if roh is None or isinstance(roh, bool):
        return None
    try:
        wert = float(roh)
        return wert if isfinite(wert) else None
    except (TypeError, ValueError):
        return None


def _glaette_werte(werte: list[float], fenster: int) -> list[float]:
    """Zentrierter gleitender Mittelwert gegen einzelne Sensor-Ausreisser."""
    if fenster <= 1 or len(werte) <= 1:
        return list(werte)

    halb = fenster // 2
    return [
        sum(werte[max(0, i - halb) : min(len(werte), i + halb + 1)])
        / (min(len(werte), i + halb + 1) - max(0, i - halb))
        for i in range(len(werte))
    ]


def _mit_utc(datum: datetime) -> datetime:
    """Stellt sicher, dass ein Datum fuer Vergleiche immer eine Zeitzone hat."""
    return datum.replace(tzinfo=timezone.utc) if datum.tzinfo is None else datum


def _runde_prozente_auf_100(prozentwerte: Sequence[float]) -> list[int]:
    """Rundet Prozentwerte nach dem Groesste-Reste-Verfahren auf exakt 100 %."""
    if not prozentwerte or sum(prozentwerte) <= 0.0:
        return [0] * len(prozentwerte)

    basis = [int(wert) for wert in prozentwerte]
    rest_punkte = 100 - sum(basis)

    if rest_punkte > 0:
        reste = [wert - ganz for wert, ganz in zip(prozentwerte, basis)]
        reihenfolge = sorted(
            range(len(prozentwerte)),
            key=lambda i: (reste[i], prozentwerte[i], -i),
            reverse=True,
        )
        for index in reihenfolge[:rest_punkte]:
            basis[index] += 1

    return basis


def _loese_aktivitaet_auf(
    aktivitaet: Aktivitaet | int,
    datenquelle: LeistungsDatenQuelle = daten,
) -> Aktivitaet:
    """Liefert ein Aktivitaetsobjekt direkt oder laedt es anhand der ID ueber die Datenquelle."""
    if isinstance(aktivitaet, bool):
        raise TypeError("aktivitaet muss ein Aktivitaet-Objekt oder eine activity_id (int) sein.")
    if isinstance(aktivitaet, int):
        return datenquelle.aktivitaet(aktivitaet)
    return aktivitaet


def _hole_messpunkte(
    aktivitaet: Aktivitaet,
    messpunkte_nachladen: bool,
    datenquelle: LeistungsDatenQuelle = daten,
) -> Sequence[Messpunkt]:
    """Nutzt vorhandene Messpunkte oder laedt sie ueber die Datenquelle nach."""
    if aktivitaet.messpunkte or not messpunkte_nachladen:
        return aktivitaet.messpunkte
    return datenquelle.messpunkte(aktivitaet.activity_id)


# =========================================================
# KERNBERECHNUNG (SEGMENTIERUNG -> GLAETTUNG -> ZEITINTEGRATION)
# =========================================================


def _teile_in_segmente(messpunkte: Sequence[Messpunkt]) -> list[list[tuple[float, float]]]:
    """Gruppiert zusammenhaengende, bewegte Messpunkte in einzelne Abschnitte.

    Bei Stillstand (Ampel), fehlendem Wattwert oder einer Zeitluecke > 15 s
    wird ein neuer Abschnitt gestartet. So werden Pausen weder als Fahrzeit
    gezaehlt noch ueber die Pause hinweg geglaettet.
    """
    sortiert = sorted(messpunkte, key=lambda p: (p.elapsed_seconds, p.point_index))
    segmente: list[list[tuple[float, float]]] = []
    aktuell: list[tuple[float, float]] = []

    for punkt in sortiert:
        watt = _extrahiere_watt(punkt) if punkt.moving else None
        if watt is None:
            if aktuell:
                segmente.append(aktuell)
                aktuell = []
            continue

        zeit = float(punkt.elapsed_seconds)
        if aktuell and (zeit - aktuell[-1][0] > MAX_ZEITLUECKE_S):
            segmente.append(aktuell)
            aktuell = []

        aktuell.append((zeit, watt))

    if aktuell:
        segmente.append(aktuell)

    return segmente


def _berechne_zonen_sekunden(
    messpunkte: Sequence[Messpunkt],
    grenzen: Sequence[Zonengrenze],
    glaettungsfenster: int,
) -> list[float]:
    """Summiert die aktiven Sekunden je Zone ueber alle zusammenhaengenden Abschnitte."""
    zonen_sekunden = [0.0] * len(grenzen)

    for segment in _teile_in_segmente(messpunkte):
        if len(segment) == 1:
            _, einzel_watt = segment[0]
            zonen_sekunden[_bestimme_zonen_index(einzel_watt, grenzen)] += 1.0
            continue

        zeiten = [eintrag[0] for eintrag in segment]
        watt_geglaettet = _glaette_werte([eintrag[1] for eintrag in segment], glaettungsfenster)

        for i in range(len(segment) - 1):
            dt = zeiten[i + 1] - zeiten[i]
            if dt <= 0:
                continue
            intervall_watt = 0.5 * (watt_geglaettet[i] + watt_geglaettet[i + 1])
            zonen_sekunden[_bestimme_zonen_index(intervall_watt, grenzen)] += dt

    return zonen_sekunden


def _baue_auswertung(
    ftp: float,
    grenzen: Sequence[Zonengrenze],
    zonen_sekunden: Sequence[float],
    ausgewertete_aktivitaeten: int,
    hinweis: str | None = None,
) -> LeistungszonenAuswertung:
    """Verpackt die berechneten Sekunden in das fertige Auswertungsobjekt."""
    gesamt = sum(zonen_sekunden)
    prozentwerte = [(sek / gesamt * 100.0) if gesamt > 0 else 0.0 for sek in zonen_sekunden]
    gerundet = _runde_prozente_auf_100(prozentwerte)
    zonen = []

    for grenze, sek, prozent, prozent_gerundet in zip(grenzen, zonen_sekunden, prozentwerte, gerundet):
        zonen.append(
            Leistungszone(
                zone=grenze.zone,
                name=grenze.name,
                min_watts=grenze.min_watts,
                max_watts=grenze.max_watts,
                watt_bereich_text=grenze.text,
                sekunden=sek,
                prozent=prozent,
                prozent_gerundet=prozent_gerundet,
            )
        )

    return LeistungszonenAuswertung(
        ftp_watts=ftp,
        gesamt_sekunden=gesamt,
        ausgewertete_aktivitaeten=ausgewertete_aktivitaeten,
        zonen=zonen,
        hinweis=hinweis,
    )


# =========================================================
# OEFFENTLICHE HAUPTFUNKTIONEN
# =========================================================


def berechne_leistungszonen_aktivitaet(
    aktivitaet: Aktivitaet | int,
    ftp: float = DEFAULT_FTP_WATTS,
    *,
    messpunkte_nachladen: bool = True,
    glaettungsfenster: int = DEFAULT_SMOOTHING_WINDOW,
    datenquelle: LeistungsDatenQuelle = daten,
) -> LeistungszonenAuswertung:
    """Berechnet die 7 Coggan-Leistungszonen fuer eine einzelne Aktivitaet."""
    ftp_val = _pruefe_ftp(ftp)
    grenzen = berechne_zonengrenzen(ftp_val)
    akt = _loese_aktivitaet_auf(aktivitaet, datenquelle)

    messpunkte = _hole_messpunkte(akt, messpunkte_nachladen, datenquelle)
    sekunden = _berechne_zonen_sekunden(messpunkte, grenzen, glaettungsfenster)
    hat_werte = sum(sekunden) > 0
    hinweis = None if hat_werte else f"Fuer '{akt.name}' gibt es keine Watt-Messpunkte."

    return _baue_auswertung(
        ftp=ftp_val,
        grenzen=grenzen,
        zonen_sekunden=sekunden,
        ausgewertete_aktivitaeten=1 if hat_werte else 0,
        hinweis=hinweis,
    )


# Bestehende öffentliche Filter- und Ladeoptionen der Zeitraumabfrage.
def berechne_leistungszonen_zeitraum(  # pylint: disable=too-many-arguments,too-many-locals
    aktivitaeten: Iterable[Aktivitaet | int],
    ftp: float = DEFAULT_FTP_WATTS,
    *,
    tage: int | None = None,
    start_datum: datetime | None = None,
    end_datum: datetime | None = None,
    sportarten: Iterable[str] | None = None,
    messpunkte_nachladen: bool = True,
    glaettungsfenster: int = DEFAULT_SMOOTHING_WINDOW,
    datenquelle: LeistungsDatenQuelle = daten,
) -> LeistungszonenAuswertung:
    """Fasst die Leistungszonen ueber mehrere Aktivitaeten zusammen (z. B. 30, 90, 180 Tage)."""
    ftp_val = _pruefe_ftp(ftp)
    grenzen = berechne_zonengrenzen(ftp_val)

    if tage is not None and start_datum is not None:
        raise ValueError("Bitte entweder 'tage' oder 'start_datum' angeben, nicht beides.")
    if tage is not None:
        if tage < 1:
            raise ValueError("'tage' muss mindestens 1 sein.")
        start_datum = datetime.now(timezone.utc) - timedelta(days=tage)

    erlaubte_sportarten = {s.strip().lower() for s in sportarten if s.strip()} if sportarten is not None else None

    gesamt_sekunden = [0.0] * len(grenzen)
    anzahl_ausgewertet = 0

    for eintrag in aktivitaeten:
        akt = _loese_aktivitaet_auf(eintrag, datenquelle)

        if erlaubte_sportarten and akt.sport_type.strip().lower() not in erlaubte_sportarten:
            continue

        akt_datum = _mit_utc(akt.start_date)
        if start_datum is not None and akt_datum < _mit_utc(start_datum):
            continue
        if end_datum is not None and akt_datum > _mit_utc(end_datum):
            continue

        messpunkte = _hole_messpunkte(akt, messpunkte_nachladen, datenquelle)
        akt_sekunden = _berechne_zonen_sekunden(messpunkte, grenzen, glaettungsfenster)
        if sum(akt_sekunden) > 0:
            anzahl_ausgewertet += 1
            for i in range(len(grenzen)):
                gesamt_sekunden[i] += akt_sekunden[i]

    hinweis = (
        None if anzahl_ausgewertet > 0 else "Im gewaehlten Zeitraum wurden keine Aktivitaeten mit Wattdaten gefunden."
    )

    return _baue_auswertung(
        ftp=ftp_val,
        grenzen=grenzen,
        zonen_sekunden=gesamt_sekunden,
        ausgewertete_aktivitaeten=anzahl_ausgewertet,
        hinweis=hinweis,
    )


__all__ = [
    "DEFAULT_FTP_WATTS",
    "DEFAULT_SMOOTHING_WINDOW",
    "LeistungsDatenQuelle",
    "Zonengrenze",
    "Leistungszone",
    "LeistungszonenAuswertung",
    "berechne_zonengrenzen",
    "berechne_leistungszonen_aktivitaet",
    "berechne_leistungszonen_zeitraum",
]
