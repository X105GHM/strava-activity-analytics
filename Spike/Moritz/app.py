"""Berechnet die mittlere Distanz der Beispielaktivitaeten."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from Spike.Moritz.daten import aktivitaeten  # pylint: disable=wrong-import-position
from Spike.Moritz.funktionen import mittlere_distanz  # pylint: disable=wrong-import-position

MITTELWERT = mittlere_distanz(aktivitaeten)
print("mittlere Distanz über alle Aktivitäten:", MITTELWERT, "km")
