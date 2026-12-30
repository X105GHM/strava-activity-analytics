#Ki-Nutzng: -Verbesserung/fehlersuche der Grundlogik 
#           -Überarbeitung der Schnittstellen
#           -Prüfen auf Einhaltung der SOLID-Prinzipien

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Protocol, Sequence
from ..schnittstelle.interface import daten


# --- 0. Modulkonstanten ---
STANDARD_HFMAX: float = 200.0


# --- 1. Schlanke Schnittstellen (Interface Segregation) ---

class MesspunktProtokoll(Protocol):
    """Definiert, dass ein Messpunkt nur Zeit und Herzfrequenz bereitstellen muss."""
    elapsed_seconds: float | int
    heartrate_bpm: float | int | None
    moving: bool | None


class AktivitaetProtokoll(Protocol):
    """Definiert, dass eine Aktivität nur eine Liste/Sequenz von Messpunkten braucht."""
    messpunkte: Sequence[MesspunktProtokoll]


# --- 2. Austauschbares Zonenmodell (Single Responsibility, Open/Closed, Liskov) ---

class ZonenModell(ABC):
    """Abstrakte Basis für Herzfrequenz-Zonenmodelle."""

    @abstractmethod
    def hole_grenzen(self) -> dict[str, tuple[float, float]]:
        pass

    @abstractmethod
    def bestimme_zone(self, puls_wert: float) -> str:
        pass

    def hole_hfmax_info(self) -> tuple[float | None, bool]:
        """Gibt (verwendete_hfmax, ist_standardwert) zurück."""
        return None, False


class StandardZonenModell(ZonenModell):
    """
    Standard-Zonenmodell (50 % bis 100 % der HFmax).
    Kapselt die Berechnung der Zonengrenzen und die Zuordnung eines Pulswertes.
    """

    def __init__(self, HFmaxExtern: int | float | None = None) -> None:

        if HFmaxExtern is None:
            self.HFmax = STANDARD_HFMAX
            self.hfmax_ist_standard = True
        elif (
            isinstance(HFmaxExtern, bool)
            or not isinstance(HFmaxExtern, (int, float))
            or HFmaxExtern <= 0
        ):
            raise ValueError(
                f"HFmaxExtern muss eine positive Zahl oder None sein, erhalten: {HFmaxExtern!r}"
            )
        else:
            self.HFmax = float(HFmaxExtern)
            self.hfmax_ist_standard = False

        # Zonengrenzen berechnen
        self.Zone_1 = (self.HFmax * 0.50, self.HFmax * 0.60)
        self.Zone_2 = (self.HFmax * 0.60, self.HFmax * 0.70)
        self.Zone_3 = (self.HFmax * 0.70, self.HFmax * 0.80)
        self.Zone_4 = (self.HFmax * 0.80, self.HFmax * 0.90)
        self.Zone_5 = (self.HFmax * 0.90, self.HFmax)

    def hole_hfmax_info(self) -> tuple[float | None, bool]:
        return self.HFmax, self.hfmax_ist_standard    

    def hole_grenzen(self) -> dict[str, tuple[float, float]]:
        return {
            "Zone 1": self.Zone_1,
            "Zone 2": self.Zone_2,
            "Zone 3": self.Zone_3,
            "Zone 4": self.Zone_4,
            "Zone 5": self.Zone_5,
        }

    def bestimme_zone(self, puls_wert: float) -> str:
        # Wert oberhalb von HFmax auf HFmax begrenzen
        if puls_wert > self.HFmax:
            puls_wert = self.HFmax

        if self.Zone_1[0] <= puls_wert < self.Zone_1[1]:
            return "Zone 1"
        elif self.Zone_2[0] <= puls_wert < self.Zone_2[1]:
            return "Zone 2"
        elif self.Zone_3[0] <= puls_wert < self.Zone_3[1]:
            return "Zone 3"
        elif self.Zone_4[0] <= puls_wert < self.Zone_4[1]:
            return "Zone 4"
        elif self.Zone_5[0] <= puls_wert <= self.Zone_5[1]:
            return "Zone 5"
        else:
            return "Keine Zone"


# --- 3. Ergebnisobjekt für das Frontend ---

@dataclass
class ZonenErgebnis:
    """Bündelt alle Auswertungsergebnisse für das Frontend."""
    Grenzen_der_Zonen: dict[str, tuple[float, float]]
    Aktuelle_Zone_Auswertung: list[dict[str, Any]]
    Dauer_pro_Zone_Sekunden: dict[str, float]
    Prozentuale_Verteilung: dict[str, float]
    Verwendete_HFmax: float | None = None
    HFmax_Ist_Standard: bool = False
    Bewegungszeit_Sekunden: float = 0.0
    Gesamtzeit_Sekunden: float = 0.0


# --- 4. Hauptklasse (Dependency Inversion & zeitgewichtete Auswertung) ---

class HerzfrequenzAnalyse:
    """
    Kapselt die zeitgewichtete Herzfrequenz-Zonenauswertung für eine Aktivität.
    """

    def __init__(
        self,
        aktivitaet: AktivitaetProtokoll,
        HFmaxExtern: int | float | None = None,
        zonen_modell: ZonenModell | None = None,
        PAUSEN_GRENZE_SEKUNDEN: float = 10.0,
        nur_bewegungszeit: bool = True,

    ) -> None:
        """
        Initialisiert die Analyse.
        Behält die alte Schnittstelle bei: HerzfrequenzAnalyse(aktivitaet, HFmaxExtern=...)
        """
        self.aktivitaet = aktivitaet
        self.PAUSEN_GRENZE_SEKUNDEN = PAUSEN_GRENZE_SEKUNDEN
        self.nur_bewegungszeit = nur_bewegungszeit
        

        # Nutzt entweder ein von außen übergebenes ZonenModell oder das StandardZonenModell
        if zonen_modell is not None:
            self.zonen_modell = zonen_modell
        else:
            self.zonen_modell = StandardZonenModell(HFmaxExtern=HFmaxExtern)

    @staticmethod
    def _normalisiere_moving(wert: Any) -> bool | None:
        if wert is None or isinstance(wert, bool):
            return wert
        if isinstance(wert, (int, float)):
            return bool(wert)
        if isinstance(wert, str):
            text = wert.strip().lower()
            if text in ("true", "1", "yes"):
                return True
            if text in ("false", "0", "no"):
                return False
        return None        

    def auswerten(self) -> ZonenErgebnis:
        """
        Wertet alle Messpunkte der Aktivität zeitgewichtet über 'elapsed_seconds' aus.

        Zehn-Sekunden-Regel & Zeitmessung:   Dokumentation der 10-Sekunden-Regel ergänzt
- Ein Messpunktabstand bis einschließlich PAUSEN_GRENZE_SEKUNDEN (Standard: 10 s)
          wird regulär bewertet. Ein Abstand strikt größer als 10 s (delta_t > 10.0) gilt
          vollständig als Datenlücke – selbst wenn moving=True gesetzt ist.
- Gesamtzeit_Sekunden und Bewegungszeit_Sekunden werden unabhängig vom Modus
          'nur_bewegungszeit' berechnet. 'nur_bewegungszeit' steuert ausschließlich, ob
          Pausen/Datenlücken aus den Pulszonen herausgehalten werden und welche Zeit als
          100-%-Basis für die Prozentverteilung dient.
        """
        grenzen_der_zonen = self.zonen_modell.hole_grenzen()
        zeiten_sekunden: dict[str, float] = {
            zonen_name: 0.0 for zonen_name in grenzen_der_zonen
        }
        zeiten_sekunden["Keine Zone"] = 0.0
        zeiten_sekunden["Fehlender Puls"] = 0.0
        zeiten_sekunden["Pause / Datenlücke"] = 0.0

        gesamt_zeit = 0.0
        bewegungs_zeit = 0.0
        Aktuelle_Zone_Auswertung: list[dict[str, Any]] = []

        messpunkte = getattr(self.aktivitaet, "messpunkte", []) or []
        vektor_laenge = len(messpunkte)

        for x in range(vektor_laenge):
            aktueller_messpunkt = messpunkte[x]
            aktueller_puls = aktueller_messpunkt.heartrate_bpm
            aktuelle_zeit = float(aktueller_messpunkt.elapsed_seconds)
            ist_in_bewegung = self._normalisiere_moving(
                getattr(aktueller_messpunkt, "moving", None)
            )

            # 1. Zeitspanne (delta_t) berechnen: letzter Punkt = 0.0 s
            if x < vektor_laenge - 1:
                naechste_zeit = float(messpunkte[x + 1].elapsed_seconds)
                delta_t = max(0.0, naechste_zeit - aktuelle_zeit)
            else:
                delta_t = 0.0

            # 2. Pausen, Datenlücken, fehlenden Puls und Zonen trennen
            ist_datenluecke = delta_t > self.PAUSEN_GRENZE_SEKUNDEN
            ist_standzeit = (ist_in_bewegung is False)
            ist_pause_oder_luecke = ist_datenluecke or ist_standzeit

            gesamt_zeit += delta_t  
            if not ist_pause_oder_luecke:  
                bewegungs_zeit += delta_t

            # 3. Zuordnung der Zone
            if self.nur_bewegungszeit and ist_pause_oder_luecke:
                kategorie = "Pause / Datenlücke"
                zeiten_sekunden[kategorie] += delta_t
            elif aktueller_puls is None:
                kategorie = "Fehlender Puls"
                zeiten_sekunden[kategorie] += delta_t
            else:
                kategorie = self.zonen_modell.bestimme_zone(float(aktueller_puls))
                
                if kategorie not in zeiten_sekunden:
                    zeiten_sekunden[kategorie] = 0.0
                zeiten_sekunden[kategorie] += delta_t

            Aktuelle_Zone_Auswertung.append({
                "elapsed_seconds": aktuelle_zeit,
                "heartrate_bpm": aktueller_puls,
                "moving": ist_in_bewegung,
                "zone": kategorie,
            })

        # 4. Prozentuale Verteilung berechnen
        bezugs_zeit = bewegungs_zeit if self.nur_bewegungszeit else gesamt_zeit
        prozentuale_verteilung: dict[str, float] = {}

        for schluessel, sekunden in zeiten_sekunden.items():
            if self.nur_bewegungszeit and schluessel == "Pause / Datenlücke":
                prozentuale_verteilung[schluessel] = 0.0
            elif bezugs_zeit > 0:
                prozentuale_verteilung[schluessel] = round((sekunden / bezugs_zeit) * 100, 2)
            else:
                prozentuale_verteilung[schluessel] = 0.0

        # 5. HFmax-Metadaten abrufen und Ergebnis zurückgeben
        verwendete_hfmax, hfmax_ist_standard = self.zonen_modell.hole_hfmax_info()

        return ZonenErgebnis(
            Grenzen_der_Zonen=grenzen_der_zonen,  
            Aktuelle_Zone_Auswertung=Aktuelle_Zone_Auswertung,
            Dauer_pro_Zone_Sekunden={k: round(v, 2) for k, v in zeiten_sekunden.items()},
            Prozentuale_Verteilung=prozentuale_verteilung,
            Verwendete_HFmax=verwendete_hfmax,
            HFmax_Ist_Standard=hfmax_ist_standard,
            Bewegungszeit_Sekunden=round(bewegungs_zeit, 2),
            Gesamtzeit_Sekunden=round(gesamt_zeit, 2),
        )

# --- 5. Schnittstellenfunktion für das Frontend (an interface.py angebunden) ---

def analysiere_bpm_zonen(
    activity_id: int,
    HFmaxExtern: int | float | None = None,
    zonen_modell: ZonenModell | None = None,
    PAUSEN_GRENZE_SEKUNDEN: float = 10.0,
    nur_bewegungszeit: bool = True,
) -> ZonenErgebnis:
    """
    Schnittstelle für das Frontend:
    Greift auf die gemeinsame Instanz `daten` aus `interface.py` zu,
    lädt bei Bedarf die Messpunkte per Lazy Loading nach und führt die
    Herzfrequenz-Zonenanalyse auf demselben Aktivitätsobjekt durch.
    """
    # 1. Gemeinsames Aktivitätsobjekt über die Aktivitäts-ID holen
    aktivitaet = daten.aktivitaet(activity_id)

    # 2. Messpunkte bei Bedarf nachladen (werden von `daten` direkt in `aktivitaet.messpunkte` abgelegt)
    if not getattr(aktivitaet, "messpunkte", None):
        daten.messpunkte(activity_id)

    # 3. Analyse auf genau diesem Aktivitätsobjekt ausführen
    analyse = HerzfrequenzAnalyse(
        aktivitaet=aktivitaet,
        HFmaxExtern=HFmaxExtern,
        zonen_modell=zonen_modell,
        PAUSEN_GRENZE_SEKUNDEN=PAUSEN_GRENZE_SEKUNDEN,
        nur_bewegungszeit=nur_bewegungszeit,
    )
    return analyse.auswerten()