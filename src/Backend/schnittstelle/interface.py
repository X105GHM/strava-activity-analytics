"""Frontend und Analyse greifen über die Instanz »daten«."""

# =====================================================
#   Autor:                 Danilo
#   Erstellungsdatum:      26.11.2026
#   Zuletzt bearbeitet:    27.11.2026
#   Beschreibung:          Frontend und Analyse greifen über die Instanz »daten«
#                          auf dieselben Aktivitäten und Messpunkte zu. Sie lädt
#                          fehlende Daten und hält sie im Arbeitsspeicher.
#   Datei:                 interface.py
# =====================================================

# KI-Hinweis: Die grundlegende Struktur und das Konzept wurden selbst entwickelt.
# Die Implementierung wurde nach ersten eigenen Versuchen mit Unterstützung
# von ChatGPT überarbeitet und anhand simulierter Anwendungsfälle getestet.

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import RLock
from typing import Protocol

from ..api.server_client import DEFAULT_ATHLETE_ID, DEFAULT_BATCH_SIZE, DEFAULT_TIMEOUT
from ..datenzugriff import aktivitaeten_service
from ..modelle.datenmodell import Aktivitaet, Messpunkt

# ==========================================
# Schnittstellendefinition
# ==========================================


# Das Protocol definiert die benötigten Funktionen der Datenquelle.
# Die eigentliche Implementierung befindet sich in aktivitaeten_service.py.
# Dadurch kann die Datenquelle bei Bedarf ausgetauscht werden.
class AktivitaetenQuelle(Protocol):
    """Die drei Leseoperationen des bestehenden Aktivitätenservice."""

    def lade_aktivitaeten(
        self,
        *,
        offset: int,
        limit: int,
        athlete_id: int,
        config_path: str | Path | None,
        timeout: float,
    ) -> tuple[list[Aktivitaet], int, bool]:
        """Lädt die Grunddaten der Aktivitäten."""

    def lade_aktivitaetsdetails(
        self,
        aktivitaet: Aktivitaet | int,
        *,
        athlete_id: int,
        config_path: str | Path | None,
        timeout: float,
    ) -> Aktivitaet:
        """Ergänzt ein übergebenes Objekt oder erstellt eines zur ID."""

    def lade_messpunkte(
        self,
        aktivitaet: Aktivitaet,
        *,
        config_path: str | Path | None,
        timeout: float,
    ) -> list[Messpunkt]:
        """Lädt die Messpunkte der übergebenen Aktivität."""


# ==========================================
# Interne Objektverwaltung
# ==========================================


@dataclass
class _Eintrag:
    aktivitaet: Aktivitaet

    # Separate Ladezustände, da auch eine leere Messpunktliste
    # ein gültiges Ergebnis der Serveranfrage sein kann.
    details_geladen: bool = False
    messpunkte_geladen: bool = False


# ==========================================
# Aktivitätenspeicher
# ==========================================


class AktivitaetenSpeicher:
    """Hält pro Aktivitäts-ID ein Modellobjekt. Listenseiten verweisen darauf."""

    def __init__(
        self,
        quelle: AktivitaetenQuelle = aktivitaeten_service,
        *,
        config_path: str | Path | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._quelle = quelle
        self._config_path = config_path
        self._timeout = timeout

        # Zentrale Speicherung der Aktivitätsobjekte anhand ihrer ID.
        # Die Referenzen bleiben erhalten, solange sie im Dictionary liegen.
        self._eintraege: dict[int, _Eintrag] = {}

        # Schlüssel: (athlete_id, offset, limit)
        # Wert: (Liste der Aktivitäts-IDs, next_offset, has_more)
        # Hier werden nur die IDs und nicht erneut die Objekte gespeichert.
        self._seiten: dict[tuple[int, int, int], tuple[list[int], int, bool]] = {}

        # Schutz vor gleichzeitigen Ladezugriffen mehrerer Threads.
        # Ein RLock kann im Gegensatz zu einem normalen Lock mehrfach
        # durch denselben Thread belegt werden.
        self._sperre = RLock()

    # ==========================================
    # Aktivitätenübersicht laden
    # ==========================================

    def aktivitaeten(
        self,
        offset: int = 0,
        limit: int = DEFAULT_BATCH_SIZE,
        athlete_id: int = DEFAULT_ATHLETE_ID,
    ) -> tuple[list[Aktivitaet], int, bool]:
        """Liefert eine Seite in Serverreihenfolge, Folgeoffset und Fortsetzungsflag."""

        schluessel = (athlete_id, offset, limit)

        with self._sperre:

            # Serveranfrage nur dann ausführen, wenn die Seite
            # noch nicht im Arbeitsspeicher vorhanden ist.
            if schluessel not in self._seiten:
                seite, next_offset, has_more = self._quelle.lade_aktivitaeten(
                    offset=offset,
                    limit=limit,
                    athlete_id=athlete_id,
                    config_path=self._config_path,
                    timeout=self._timeout,
                )
                ids = []

                for aktivitaet in seite:

                    # setdefault() verhindert das Überschreiben bereits
                    # gespeicherter Objekte und ihrer nachgeladenen Daten.
                    self._eintraege.setdefault(aktivitaet.activity_id, _Eintrag(aktivitaet))
                    ids.append(aktivitaet.activity_id)

                self._seiten[schluessel] = ids, next_offset, has_more

            ids, next_offset, has_more = self._seiten[schluessel]

            # Neue Liste mit Referenzen auf die vorhandenen Objekte erstellen.
            # Die Aktivitätsobjekte selbst werden dabei nicht kopiert.
            return (
                [self._eintraege[nr].aktivitaet for nr in ids],
                next_offset,
                has_more,
            )

    # ==========================================
    # Einzelne Aktivität und Details laden
    # ==========================================

    def aktivitaet(
        self,
        activity_id: int,
        *,
        mit_details: bool = False,
        athlete_id: int = DEFAULT_ATHLETE_ID,
    ) -> Aktivitaet:
        """Liefert das vorhandene Objekt. Unbekannte IDs werden per Detailabruf geladen."""

        # bool wird separat ausgeschlossen, da bool in Python von int erbt.
        if isinstance(activity_id, bool) or not isinstance(activity_id, int):
            raise TypeError("activity_id muss eine ganze Zahl sein.")
        if activity_id < 1:
            raise ValueError("activity_id muss positiv sein.")

        with self._sperre:

            # get() gibt None zurück, falls die ID noch nicht vorhanden ist.
            eintrag = self._eintraege.get(activity_id)

            # Daten nur nachladen, wenn die Aktivität noch nicht existiert
            # oder die angeforderten Details noch nicht geladen wurden.
            if eintrag is None or (mit_details and not eintrag.details_geladen):

                # Bei einer unbekannten Aktivität wird die ID übergeben.
                # Ansonsten wird das bestehende Objekt übergeben und vom
                # Aktivitätenservice direkt aktualisiert.
                objekt = self._quelle.lade_aktivitaetsdetails(
                    activity_id if eintrag is None else eintrag.aktivitaet,
                    athlete_id=athlete_id,
                    config_path=self._config_path,
                    timeout=self._timeout,
                )

                # Nur bei einer unbekannten ID einen neuen Eintrag erstellen.
                # Bestehende Referenzen bleiben dadurch weiterhin gültig.
                if eintrag is None:
                    eintrag = _Eintrag(objekt)
                    self._eintraege[activity_id] = eintrag

                # Ladezustand erst nach erfolgreicher Serveranfrage setzen.
                eintrag.details_geladen = True

            return eintrag.aktivitaet

    # ==========================================
    # Messpunkte laden
    # ==========================================

    def messpunkte(
        self,
        activity_id: int,
        *,
        athlete_id: int = DEFAULT_ATHLETE_ID,
    ) -> list[Messpunkt]:
        """Lädt Streams einmal pro Aktivität. Auch ein leeres Ergebnis ist gültig."""

        with self._sperre:

            # aktivitaet() verwendet ebenfalls die Sperre.
            # Aus diesem Grund wird ein RLock statt eines normalen Lock benötigt,
            # da sich der Thread sonst selbst blockieren würde (Deadlock).
            objekt = self.aktivitaet(activity_id, athlete_id=athlete_id)
            eintrag = self._eintraege[activity_id]

            # Messpunkte erst bei Bedarf herunterladen (Lazy Loading).
            if not eintrag.messpunkte_geladen:
                objekt.messpunkte = self._quelle.lade_messpunkte(
                    objekt,
                    config_path=self._config_path,
                    timeout=self._timeout,
                )
                eintrag.messpunkte_geladen = True

            # Referenz auf die im Aktivitätsobjekt gespeicherte Liste zurückgeben.
            return objekt.messpunkte


# ==========================================
# Gemeinsame Instanz
# ==========================================

# Frontend und Analyse importieren dieselbe Instanz und greifen dadurch
# innerhalb desselben Python-Prozesses auf dieselben Objekte zu.
# Beim Erstellen der Instanz werden noch keine Serveranfragen ausgeführt.
daten = AktivitaetenSpeicher()
