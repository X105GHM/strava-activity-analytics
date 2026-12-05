from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Protocol, Sequence


# --- 1. Schlanke Schnittstellen (Interface Segregation) ---

class MesspunktProtokoll(Protocol):
    """Definiert, dass ein Messpunkt nur Zeit und Herzfrequenz bereitstellen muss."""
    elapsed_seconds: float | int
    heartrate_bpm: float | int | None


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


class StandardZonenModell(ZonenModell):
    """
    Standard-Zonenmodell (50 % bis 100 % der HFmax).
    Kapselt die Berechnung der Zonengrenzen und die Zuordnung eines Pulswertes.
    """

    def __init__(self, HFmaxExtern: int | float | None = None) -> None:
        # Sichere Prüfung von HFmaxExtern (inkl. Ausschluss von True/False)
        if (
            isinstance(HFmaxExtern, (int, float))
            and not isinstance(HFmaxExtern, bool)
            and HFmaxExtern > 0
        ):
            self.HFmax = float(HFmaxExtern)
        else:
            self.HFmax = 200.0

        # Zonengrenzen berechnen
        self.Zone_1 = (self.HFmax * 0.50, self.HFmax * 0.60)
        self.Zone_2 = (self.HFmax * 0.60, self.HFmax * 0.70)
        self.Zone_3 = (self.HFmax * 0.70, self.HFmax * 0.80)
        self.Zone_4 = (self.HFmax * 0.80, self.HFmax * 0.90)
        self.Zone_5 = (self.HFmax * 0.90, self.HFmax)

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
    ) -> None:
        """
        Initialisiert die Analyse.
        Behält die alte Schnittstelle bei: HerzfrequenzAnalyse(aktivitaet, HFmaxExtern=...)
        """
        self.aktivitaet = aktivitaet
        self.PAUSEN_GRENZE_SEKUNDEN = PAUSEN_GRENZE_SEKUNDEN

        # Nutzt entweder ein von außen übergebenes ZonenModell oder das StandardZonenModell
        if zonen_modell is not None:
            self.zonen_modell = zonen_modell
        else:
            self.zonen_modell = StandardZonenModell(HFmaxExtern=HFmaxExtern)

    def auswerten(self) -> ZonenErgebnis:
        """
        Wertet alle Messpunkte der Aktivität zeitgewichtet über 'elapsed_seconds' aus.
        """
        GesamtZonen = 0.0
        Z_Zone_1 = 0.0
        Z_Zone_2 = 0.0
        Z_Zone_3 = 0.0
        Z_Zone_4 = 0.0
        Z_Zone_5 = 0.0
        Z_Keine_Zone = 0.0

        Prozent_Zone_1 = 0.0
        Prozent_Zone_2 = 0.0
        Prozent_Zone_3 = 0.0
        Prozent_Zone_4 = 0.0
        Prozent_Zone_5 = 0.0
        Prozent_Keine_Zone = 0.0

        Aktuelle_Zone_Auswertung: list[dict[str, Any]] = []

        messpunkte = getattr(self.aktivitaet, "messpunkte", []) or []
        VektorLänge = len(messpunkte)
        x = 0

        while x < VektorLänge:
            aktueller_messpunkt = messpunkte[x]
            aktueller_puls = aktueller_messpunkt.heartrate_bpm
            aktuelle_zeit = float(aktueller_messpunkt.elapsed_seconds)

            # 1. Zeitspanne (delta_t) bis zum nächsten Messpunkt berechnen
            if x < VektorLänge - 1:
                naechste_zeit = float(messpunkte[x + 1].elapsed_seconds)
                delta_t = max(0.0, naechste_zeit - aktuelle_zeit)
            else:
                delta_t = 1.0

            # 2. Fehlende Werte oder gültige Pulswerte auswerten
            if aktueller_puls is None:
                aktuelle_Zone = "Keine Zone"
                Z_Keine_Zone += delta_t
                GesamtZonen += delta_t
            else:
                # Zone über das austauschbare Modell bestimmen
                aktuelle_Zone = self.zonen_modell.bestimme_zone(float(aktueller_puls))

                # Pausenbehandlung bei Lücken > PAUSEN_GRENZE_SEKUNDEN
                if delta_t > self.PAUSEN_GRENZE_SEKUNDEN:
                    aktive_zeit = 1.0
                    pausen_zeit = delta_t - 1.0
                    Z_Keine_Zone += pausen_zeit
                else:
                    aktive_zeit = delta_t

                # Aktive Zeit auf die passende Zone addieren
                if aktuelle_Zone == "Zone 1":
                    Z_Zone_1 += aktive_zeit
                elif aktuelle_Zone == "Zone 2":
                    Z_Zone_2 += aktive_zeit
                elif aktuelle_Zone == "Zone 3":
                    Z_Zone_3 += aktive_zeit
                elif aktuelle_Zone == "Zone 4":
                    Z_Zone_4 += aktive_zeit
                elif aktuelle_Zone == "Zone 5":
                    Z_Zone_5 += aktive_zeit
                else:
                    Z_Keine_Zone += aktive_zeit

                GesamtZonen += delta_t

            # Messpunkt mit Zeitbezug speichern
            Aktuelle_Zone_Auswertung.append({
                "elapsed_seconds": aktuelle_zeit,
                "heartrate_bpm": aktueller_puls,
                "zone": aktuelle_Zone,
            })

            x += 1

        # 3. Prozentuale Verteilung berechnen
        if GesamtZonen > 0:
            Prozent_Zone_1 = round((Z_Zone_1 / GesamtZonen) * 100, 2)
            Prozent_Zone_2 = round((Z_Zone_2 / GesamtZonen) * 100, 2)
            Prozent_Zone_3 = round((Z_Zone_3 / GesamtZonen) * 100, 2)
            Prozent_Zone_4 = round((Z_Zone_4 / GesamtZonen) * 100, 2)
            Prozent_Zone_5 = round((Z_Zone_5 / GesamtZonen) * 100, 2)
            Prozent_Keine_Zone = round((Z_Keine_Zone / GesamtZonen) * 100, 2)

        return ZonenErgebnis(
            Grenzen_der_Zonen=self.zonen_modell.hole_grenzen(),
            Aktuelle_Zone_Auswertung=Aktuelle_Zone_Auswertung,
            Dauer_pro_Zone_Sekunden={
                "Zone 1": round(Z_Zone_1, 2),
                "Zone 2": round(Z_Zone_2, 2),
                "Zone 3": round(Z_Zone_3, 2),
                "Zone 4": round(Z_Zone_4, 2),
                "Zone 5": round(Z_Zone_5, 2),
                "Keine Zone": round(Z_Keine_Zone, 2),
            },
            Prozentuale_Verteilung={
                "Zone 1": Prozent_Zone_1,
                "Zone 2": Prozent_Zone_2,
                "Zone 3": Prozent_Zone_3,
                "Zone 4": Prozent_Zone_4,
                "Zone 5": Prozent_Zone_5,
                "Keine Zone": Prozent_Keine_Zone,
            },
        )



