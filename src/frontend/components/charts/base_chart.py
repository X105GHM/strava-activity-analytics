"""Abstrakte Basisklasse für alle Diagramme."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Abstrakte Basisklasse für alle Diagramme.
#                          Gibt render() vor und stellt gemeinsame
#                          Hilfsmethoden bereit.
#   Datei:                 base_chart.py
# =====================================================

from abc import ABC, abstractmethod

import pandas as pd


class Chart(ABC):
    """Gemeinsame Schnittstelle der Messwertdiagramme."""

    def __init__(self, dataframe: pd.DataFrame) -> None:
        self.dataframe = dataframe

    @abstractmethod
    def render(self) -> None:
        """Zeichnet den Chart in Streamlit."""

    def _has_values(self, column: str) -> bool:
        has_values = self.dataframe.notna().any()
        columns = self.dataframe.columns[has_values]
        return column in columns
