# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Abstrakte Basisklasse für alle Diagramme.
#                          Gibt render() vor und stellt gemeinsame
#                          Hilfsmethoden bereit.
#   Datei:                 base_chart.py
# =====================================================

import pandas as pd
from abc import ABC,abstractmethod


class Chart(ABC):
    def __init__(self,dataframe:pd.DataFrame)-> None:
        self.dataframe = dataframe

    @abstractmethod
    def render(self)->None:
        """Zeichnet den Chart in Streamlit."""

    def _hasValues(self,column:str)->bool:
        hasValues = self.dataframe.notna().any()
        columns = self.dataframe.columns[hasValues] 
        return column in columns